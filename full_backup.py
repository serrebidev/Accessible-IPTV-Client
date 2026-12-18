"""Encrypted settings plus planning data, restored before background services start.

A private pending file is a redo journal: after a crash startup finishes the same
transaction before it can launch a scheduler. Paths always come from the app,
never from the imported document. Legacy backups replace settings only.
"""
import base64
import copy
import json
import logging
import os
import re
import tempfile
import time

from cryptography.fernet import InvalidToken
import dvr
import programme_reminders as reminders
import saved_searches
import settings_backup
from i18n import gettext as _

LIMIT = 16 * 1024 * 1024
FORMAT = "accessible-iptv-settings-v2"
LOG = logging.getLogger(__name__)


def sync_directory(path):
    if os.name != "posix":
        return
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _sync_committed_directory(directory):
    """Keep the caller's result consistent with an already visible commit."""
    try:
        sync_directory(directory)
    except OSError:
        LOG.warning("Could not sync directory after committing the restore: %s", directory, exc_info=True)


def atomic_json(path, value, *, max_bytes=None, require_directory_sync=True):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=directory, prefix="restore-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, allow_nan=False)
            handle.flush()
            if max_bytes is not None and os.fstat(handle.fileno()).st_size > max_bytes:
                raise ValueError(_("Backup file is too large."))
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        if require_directory_sync:
            sync_directory(directory)
        else:
            _sync_committed_directory(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def read_json(path):
    if os.path.getsize(path) > LIMIT:
        raise ValueError(_("Backup file is too large."))
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def validate(bundle, *, now=None):
    now = time.time() if now is None else now
    bad = _("Backup settings are invalid.")
    if not isinstance(bundle, dict) or set(bundle) - {"config", "jobs", "reminders", "search_seen"}:
        raise ValueError(bad)
    data = copy.deepcopy(bundle)
    config = data.get("config")
    if (not isinstance(config, dict) or not isinstance(config.get("playlists"), list)
            or not isinstance(config.get("epgs"), list)):
        raise ValueError(bad)
    if set(data) not in ({"config"}, {"config", "jobs", "reminders", "search_seen"}):
        raise ValueError(bad)
    if "jobs" not in data:
        return data
    jobs = data["jobs"]
    if not isinstance(jobs, list) or len(jobs) > 10000:
        raise ValueError(bad)
    ids = set()
    for job in jobs:
        if not isinstance(job, dict) or not dvr.valid_stored_job(job):
            raise ValueError(bad)
        identity = job["id"]
        # Match the scheduler's lookup keys without rewriting the legacy IDs
        # in the snapshot or any existing series links.
        identity_key = str(identity)
        if (identity_key in ids
                or isinstance(identity, str) and not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", identity)
                or not reminders.valid_time(job.get("start_ts"))
                or not reminders.valid_time(job.get("stop_ts"))
                or job["stop_ts"] <= job["start_ts"]
                or not isinstance(job.get("channel"), dict)
                or not isinstance(job.get("program"), dict)
                or (job.get("title") is not None and not isinstance(job["title"], str))
                or not isinstance(job.get("format"), str)):
            raise ValueError(bad)
        ids.add(identity_key)
        if (job["status"] in {dvr.STATUS_RECORDING, dvr.STATUS_STOPPING}
                or job["status"] == dvr.STATUS_SCHEDULED and job["start_ts"] <= now):
            if job.get('repeat') in dvr.TIME_REPEATS:
                job['restore_next_occurrence'] = True
            job.update(status=dvr.STATUS_MISSED, message="")
        job["recording_id"] = None
    rows = data["reminders"]
    if not isinstance(rows, list) or len(rows) > reminders.MAX_REMINDERS or len(reminders.normalize(rows)) != len(rows):
        raise ValueError(bad)
    data["reminders"] = reminders.normalize(rows)
    for row in data["reminders"]:
        if row["end"] <= now and row["status"] in {"scheduled", "ready"}:
            row["status"] = "expired"
    data["search_seen"] = saved_searches.normalize_seen(data["search_seen"], now=now)
    return data


def export_bundle(path, bundle, password):
    # Validate without changing live job states in the backup. Sanitization is
    # for import; an export is an honest snapshot, including what was running.
    validate(bundle)
    salt = os.urandom(16)
    payload = json.dumps(bundle, ensure_ascii=False, allow_nan=False).encode("utf-8")
    envelope = {"format": FORMAT, "salt": base64.b64encode(salt).decode("ascii"),
                "data": settings_backup._cipher(password, salt).encrypt(payload).decode("ascii")}
    if len(json.dumps(envelope).encode()) > LIMIT:
        raise ValueError(_("Settings are too large to back up."))
    atomic_json(path, envelope)


class RecoveryVerificationError(ValueError):
    """The recovery copy on disk could not be verified; import must stop."""


def export_verified_bundle(path, bundle, password):
    """Write an encrypted backup and prove the file on disk decrypts back.

    Used for the recovery copy made before an import: a copy that cannot
    be read back and decrypted must block the import, with the current
    settings untouched.
    """
    export_bundle(path, bundle, password)
    try:
        restored = import_bundle(path, password)
    except Exception as exc:
        raise RecoveryVerificationError(
            _("Import stopped: the recovery copy could not be verified after writing. "
              "Your settings are unchanged.")) from exc
    if restored.get("config") != bundle.get("config"):
        raise RecoveryVerificationError(
            _("Import stopped: the recovery copy could not be verified after writing. "
              "Your settings are unchanged."))
    return path


def import_bundle(path, password):
    envelope = read_json(path)
    if isinstance(envelope, dict) and envelope.get("format") == "accessible-iptv-settings-v1":
        return validate({"config": settings_backup.import_settings(path, password)})
    if not isinstance(envelope, dict) or envelope.get("format") != FORMAT:
        raise ValueError(_("Not an Accessible IPTV settings backup."))
    try:
        salt = base64.b64decode(envelope["salt"], validate=True)
        if len(salt) != 16:
            raise ValueError("salt")
        bundle = json.loads(settings_backup._cipher(password, salt).decrypt(envelope["data"].encode("ascii")))
    except (InvalidToken, KeyError, TypeError, AttributeError, UnicodeError, ValueError) as exc:
        raise ValueError(_("Wrong password or damaged backup.")) from exc
    return validate(bundle)


def paths():
    import options
    directory = os.path.dirname(options.get_dvr_schedule_path())
    return {"config": options.get_config_write_target(), "jobs": options.get_dvr_schedule_path(),
            "reminders": os.path.join(directory, "programme-reminders.json"),
            "search_seen": os.path.join(directory, "programme-search-state.json")}


def pending_path(targets):
    return os.path.join(os.path.dirname(targets["jobs"]), "pending-restore.json")


def stage_restore(bundle, targets):
    checked = validate(bundle)
    # Startup can replay the journal from the moment the rename succeeds.
    # Reporting failure after that point would leave a refused restore queued.
    atomic_json(pending_path(targets), checked, max_bytes=LIMIT, require_directory_sync=False)


def apply_pending(targets=None):
    targets = paths() if targets is None else targets
    pending = pending_path(targets)
    if not os.path.exists(pending):
        return False
    bundle = validate(read_json(pending))
    for key, value in bundle.items():
        if key == "jobs":
            jobs = {str(job['id']): job for job in value}
            def slot(job):
                start = job['start_ts'] + dvr._number(job.get('pre_padding_minutes')) * 60
                end = job['stop_ts'] - dvr._number(job.get('post_padding_minutes')) * 60
                return (reminders.channel_key(job.get('channel')), job.get('title') or '', job.get('repeat'),
                        tuple(sorted(set(job['weekdays']))) if job.get('repeat') == 'weekdays' else (), start, end)
            existing = {slot(job) for job in value if job.get('repeat') in dvr.TIME_REPEATS}
            now = time.time()
            for job in value:
                if (job.pop('restore_next_occurrence', False) and job['status'] == dvr.STATUS_MISSED
                        and job.get('repeat') in dvr.TIME_REPEATS):
                    try:
                        successor = dvr.next_time_occurrence(job, now, future_only=True)
                    except (ValueError, OverflowError, OSError):
                        # Preserve the missed job and finish restoring the
                        # other data if the local calendar has no successor.
                        LOG.warning("Could not restore the next occurrence of %s", job["id"], exc_info=True)
                        continue
                    if slot(successor) not in existing:
                        jobs.setdefault(str(successor['id']), successor)
                        existing.add(slot(successor))
            value = {"version": 1, "jobs": list(jobs.values())}
        elif key == "reminders":
            value = {"version": 1, "reminders": value}
        atomic_json(targets[key], value)
    os.unlink(pending)
    _sync_committed_directory(os.path.dirname(os.path.abspath(pending)))
    return True
