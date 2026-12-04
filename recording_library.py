"""Local recording inventory; media and metadata stay in their recording folder."""
import datetime
import json
import logging
import math
import os
from pathlib import Path
import shutil
import tempfile
import threading
import uuid
import weakref

import recording_outcome
from i18n import gettext as _
from programme_reminders import safe_title

_INDEX = ".iptv-recordings.json"
_LOCKS = weakref.WeakValueDictionary()
_LOCKS_GUARD = threading.Lock()
_MAX_INDEX_BYTES = 32 * 1024 * 1024
LOG = logging.getLogger(__name__)
_EXTENSIONS = {".mkv", ".mp4", ".ts", ".mts", ".m2ts", ".mp3", ".m4a", ".aac",
               ".flac", ".ogg", ".wav", ".mka", ".opus", ".webm", ".avi", ".mov", ".mpg"}


def _lock_for(directory):
    # A slow USB library must not serialize metadata for a different drive.
    key = os.path.normcase(os.path.realpath(directory))
    with _LOCKS_GUARD:
        lock = _LOCKS.get(key)
        if lock is None:
            lock = _LOCKS[key] = threading.RLock()
        return lock


def _read(directory, *, preserve=False, warnings=None):
    path = Path(directory) / _INDEX
    try:
        with open(path, 'rb') as handle:
            raw = handle.read(_MAX_INDEX_BYTES + 1)
        if len(raw) > _MAX_INDEX_BYTES:
            raise ValueError('Recording metadata exceeds its size limit')
        value = json.loads(raw)
        if not isinstance(value, dict):
            raise ValueError('Recording metadata is not an object')
        return value
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError):
        LOG.warning('Could not read recording metadata: %s', path, exc_info=True)
        if warnings is not None:
            warnings.append(_("Recording metadata could not be read. The media files are still available."))
        if preserve:
            # Never replace unreadable bytes unless preserving them succeeded.
            backup = path.with_name(path.name + '.corrupt-' + uuid.uuid4().hex)
            try:
                with open(path, 'rb') as source, open(backup, 'xb') as target:
                    shutil.copyfileobj(source, target)
                    target.flush()
                    os.fsync(target.fileno())
            except Exception:
                backup.unlink(missing_ok=True)
                raise
        return {}


def _valid_duration(value):
    if type(value) not in (int, float) or value < 0:
        return None
    try:
        return value if math.isfinite(value) else None
    except OverflowError:
        return None


def _local_title(value):
    if not isinstance(value, str):
        return ''
    title = value.strip()
    if len(title) > 240 or any(ord(char) < 32 for char in title):
        return ''
    return title


def _clean_info(info):
    info = info if isinstance(info, dict) else {}
    duration = _valid_duration(info.get('duration'))
    status = info.get('status')
    if not isinstance(status, str) or status not in {'completed', 'partial', 'stopped', 'failed', 'unknown'}:
        status = 'unknown'
    return dict(info, title=_local_title(info.get('title')), channel=safe_title(info.get('channel')),
                duration=duration, status=status)


def _write(directory, rows):
    fd, temporary = tempfile.mkstemp(prefix=".iptv-library-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(rows, handle, ensure_ascii=False)
            if handle.tell() > _MAX_INDEX_BYTES:
                raise ValueError(_("Recording metadata exceeds its size limit. The previous index was kept."))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, Path(directory) / _INDEX)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)


def _matches_media(info, size, modified_ns):
    return isinstance(info, dict) and info.get("size") == size and info.get("modified_ns") == modified_ns


def remember(rec, returncode):
    path = Path(rec.out_path)
    if not path.is_file() or path.is_symlink():
        return
    stamp = path.stat()
    seconds = _valid_duration(getattr(rec, "media_written_seconds", None))
    entry = {"title": safe_title(rec.title) or path.stem,
             "channel": safe_title(getattr(rec, "metadata", {}).get("channel_name")),
             "duration": seconds, "size": stamp.st_size, "modified_ns": stamp.st_mtime_ns,
             "status": getattr(rec, "outcome", None) or recording_outcome.classify(rec, returncode)}
    with _lock_for(path.parent):
        rows = _read(path.parent, preserve=True)
        previous = rows.pop(path.name, None)
        if _matches_media(previous, stamp.st_size, stamp.st_mtime_ns):
            # The file becomes visible before the watcher writes its metadata.
            # Keep a title the user saved in that interval.
            entry["title"] = _local_title(previous.get("title")) or entry["title"]
        rows[path.name] = entry
        _write(path.parent, dict(list(rows.items())[-10000:]))


def scan(directory, active_paths=(), *, canceled=lambda: False, warnings=None):
    root = Path(directory).resolve()
    active = {os.path.normcase(os.path.abspath(p)) for p in active_paths}
    with _lock_for(root):
        index = _read(root, warnings=warnings)
    result = []
    if not root.exists():
        return result
    for path in root.iterdir():
        if canceled():
            return []
        if path.is_symlink() or not path.is_file():
            continue
        if path.suffix.lower() not in _EXTENSIONS and path.name not in index:
            continue
        if os.path.normcase(str(path)) in active:
            continue
        try:
            stamp = path.stat()
        except OSError:
            continue
        info = index.get(path.name, {})
        if not _matches_media(info, stamp.st_size, stamp.st_mtime_ns):
            info = {}
        info = _clean_info(info)
        duration = info['duration']
        result.append({"path": str(path), "title": info["title"] or path.stem,
                       "channel": info["channel"], "duration": duration,
                       "status": info.get("status", "unknown"), "size": stamp.st_size,
                       "modified_ns": stamp.st_mtime_ns, "directory": str(root),
                       "date": datetime.datetime.fromtimestamp(stamp.st_mtime).strftime("%Y-%m-%d %H:%M")})
    return sorted(result, key=lambda row: (-row["modified_ns"], row["path"]))


def checked_path(directory, row, active_paths=()):
    root = Path(directory).resolve()
    path = Path(row["path"])
    if path.is_symlink() or path.resolve().parent != root or not path.is_file():
        raise ValueError(_("The recording file is no longer available."))
    stamp = path.stat()
    if (stamp.st_size, stamp.st_mtime_ns) != (row["size"], row["modified_ns"]):
        raise ValueError(_("The recording file changed. Refresh the library."))
    if os.path.normcase(str(path.resolve())) in {os.path.normcase(os.path.realpath(p)) for p in active_paths}:
        raise ValueError(_("The recording is still in use."))
    return path


def problem_log(directory, row, active_paths=()):
    """Select a finalised log only when its own footer identifies this media."""
    import recorder
    path = checked_path(directory, row, active_paths)
    base = path.with_suffix("") if path.suffix == ".part" else path
    log = Path(recorder.recording_log_path(str(path.parent), str(base)))
    unavailable = _("No matching recording log is available for this file.")
    if log.is_symlink() or log.resolve() != log or not log.is_file():
        raise ValueError(unavailable)
    # The fixed-size summary header can precede a long list of errors. Seek
    # backwards in blocks so ordinary recordings read only one small block.
    with log.open("rb") as handle:
        handle.seek(0, os.SEEK_END)
        end = handle.tell()
        overlap = b""
        marker = recorder._SUMMARY_MARKER.encode()
        while end:
            start = max(0, end - 65536)
            handle.seek(start)
            data = handle.read(end - start) + overlap
            offset = data.rfind(marker)
            if offset >= 0:
                handle.seek(start + offset)
                header = [handle.readline(8192).decode("utf-8", "replace").rstrip() for _ in range(5)]
                break
            overlap = data[:len(marker) - 1]
            end = start
        else:
            raise ValueError(unavailable)
    if len(header) < 3 or not header[1].startswith("# File: "):
        raise ValueError(unavailable)
    recorded = Path(header[1][8:]).resolve()
    if recorded != path:
        raise ValueError(unavailable)
    if header[2].startswith("# Media signature: "):
        if header[2] != f"# Media signature: {row['size']} {row['modified_ns']}":
            raise ValueError(unavailable)
    else:
        # Legacy summaries include the final path and end time, to the second.
        # A later replacement of this file must not inherit its old diagnostics.
        try:
            started = datetime.datetime.strptime(header[2], "# Started: %Y-%m-%d %H:%M:%S")
            ended = datetime.datetime.strptime(header[3].split(" (ran for ", 1)[0], "# Ended: %Y-%m-%d %H:%M:%S")
        except ValueError:
            raise ValueError(unavailable) from None
        # Compare local wall times, including both folds of a clock change.
        earliest = min(started.replace(fold=f).timestamp() for f in (0, 1))
        latest = max(ended.replace(fold=f).timestamp() for f in (0, 1))
        modified = row["modified_ns"] / 1_000_000_000
        if not earliest - 2 <= modified <= latest + 2 or log.stat().st_mtime_ns < row["modified_ns"]:
            raise ValueError(unavailable)
    return str(log)


def delete(directory, row, active_paths=()):
    with _lock_for(directory):
        path = checked_path(directory, row, active_paths)
        rows = _read(path.parent, preserve=True)
        original = dict(rows)
        rows.pop(path.name, None)
        _write(path.parent, rows)
        try:
            path.unlink()
        except OSError:
            _write(path.parent, original)
            raise


def rename_title(directory, row, title, active_paths=()):
    """Rename the displayed title without invalidating playback identities."""
    title = _local_title(title)
    if not title:
        raise ValueError(_("Enter a recording title of 1 to 240 characters."))
    with _lock_for(directory):
        path = checked_path(directory, row, active_paths)
        rows = _read(path.parent, preserve=True)
        existing = rows.get(path.name)
        # A scan can predate the final metadata write. Prefer the current
        # entry only if it still describes the same media.
        if not _matches_media(existing, row["size"], row["modified_ns"]):
            existing = {key: row[key] for key in ("channel", "duration", "status", "size", "modified_ns")}
        rows[path.name] = dict(existing, title=title)
        _write(path.parent, rows)


def _trash_root(directory, *, create=False):
    root = Path(directory).resolve()
    trash = root / ".iptv-recording-trash"
    if trash.is_symlink() or trash.resolve() != trash or (trash.exists() and not trash.is_dir()):
        raise ValueError(_("The recording trash folder is not available."))
    if create:
        trash.mkdir(exist_ok=True)
    return trash


def trash(directory, row, active_paths=()):
    """Journal metadata before the atomic, same-volume move. Never erase media."""
    with _lock_for(directory):
        path = checked_path(directory, row, active_paths)
        latest = _read(path.parent).get(path.name)
        if not _matches_media(latest, row["size"], row["modified_ns"]):
            latest = row
        entry = {key: latest.get(key, row[key])
                 for key in ("title", "channel", "duration", "status", "size", "modified_ns")}
        target = _trash_root(directory, create=True) / uuid.uuid4().hex
        target.mkdir()
        try:
            _write(target, {"file": path.name, "entry": entry})
            os.replace(path, target / path.name)
        except Exception:
            # If the move failed the source still exists. Only remove our
            # metadata; never recursively delete a directory containing media.
            (target / _INDEX).unlink(missing_ok=True)
            target.rmdir()
            raise
        # The old index row is harmless: scan requires a matching real file.
        # Do not report a successful media move as failed because of cleanup.


def _trash_row(directory, folder, warnings=None):
    if folder.is_symlink() or folder.resolve() != folder or not folder.is_dir() or not all(c in "0123456789abcdef" for c in folder.name) or len(folder.name) != 32:
        return None
    manifest = _read(folder, warnings=warnings)
    name, info = manifest.get("file"), manifest.get("entry")
    if not isinstance(name, str) or Path(name).name != name or name in (".", "..") or not isinstance(info, dict):
        return None
    path = folder / name
    if path.is_symlink() or path.resolve() != path or not path.is_file():
        return None
    try:
        stamp = path.stat()
    except OSError:
        return None
    if (info.get("size"), info.get("modified_ns")) != (stamp.st_size, stamp.st_mtime_ns):
        return None
    return dict(_clean_info(info), path=str(path), trash_id=folder.name, original_name=name,
                directory=str(Path(directory).resolve()),
                date=datetime.datetime.fromtimestamp(stamp.st_mtime).strftime("%Y-%m-%d %H:%M"))


def scan_trash(directory, *, canceled=lambda: False, warnings=None):
    root = _trash_root(directory)
    if not root.exists():
        return []
    rows = []
    for folder in root.iterdir():
        if canceled():
            return []
        row = _trash_row(directory, folder, warnings)
        if row is not None:
            rows.append(row)
    return sorted(rows, key=lambda row: (-row["modified_ns"], row["path"]))


def _checked_trash(directory, row):
    root = _trash_root(directory)
    identity = str(row.get("trash_id", ""))
    if len(identity) != 32 or not all(c in "0123456789abcdef" for c in identity):
        raise ValueError(_("The recording file is no longer available."))
    folder = root / identity
    if folder.is_symlink():
        raise ValueError(_("The recording file is no longer available."))
    current = _trash_row(directory, folder)
    if current is None or current != row:
        raise ValueError(_("The recording file changed. Refresh the library."))
    return folder, Path(current["path"])


def _discard_restore_copy(destination, stamp):
    try:
        if os.path.samestat(destination.lstat(), stamp):
            destination.unlink()
    except FileNotFoundError:
        LOG.debug("Unfinished restore copy is already absent: %s", destination, exc_info=True)
    except OSError:
        LOG.warning("Could not remove unfinished restore at %s", destination, exc_info=True)


def _copy_restore_media(source, destination, source_stamp):
    stamp = None
    try:
        with destination.open("xb") as target:
            stamp = os.fstat(target.fileno())
            with source.open("rb") as handle:
                shutil.copyfileobj(handle, target)
            target.flush()
            if not os.path.samestat(destination.lstat(), stamp):
                raise ValueError(_("The recording file changed. Refresh the library."))
            time_target = target.fileno() if os.utime in os.supports_fd else destination
            os.utime(time_target, ns=(source_stamp.st_atime_ns, source_stamp.st_mtime_ns))
            os.fsync(target.fileno())
    except Exception:
        if stamp is not None:
            _discard_restore_copy(destination, stamp)
        raise
    return stamp


def restore(directory, row):
    """Restore without replacing another file, even if it appears concurrently."""
    with _lock_for(directory):
        folder, path = _checked_trash(directory, row)
        destination = Path(directory).resolve() / path.name
        occupied = _("A file with this name already exists in the recording folder.")
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(occupied)
        source_stamp = path.stat()
        stamp = source_stamp
        # Acquire the destination exclusively before changing its index entry.
        # Both routes leave the only trash copy available until the index is saved.
        try:
            try:
                os.link(path, destination)
            except FileExistsError:
                raise
            except OSError:
                stamp = _copy_restore_media(path, destination, source_stamp)
        except FileExistsError as error:
            raise FileExistsError(occupied) from error
        try:
            restored = destination.lstat()
            if not os.path.samestat(restored, stamp):
                raise ValueError(_("The recording file changed. Refresh the library."))
            original = _read(destination.parent, preserve=True)
            index = original.copy()
            entry = {key: row[key] for key in ("title", "channel", "duration", "status")}
            index[destination.name] = dict(entry, size=restored.st_size, modified_ns=restored.st_mtime_ns)
            _write(destination.parent, index)
            try:
                if (not os.path.samestat(destination.lstat(), stamp)
                        or not os.path.samestat(path.lstat(), source_stamp)):
                    raise ValueError(_("The recording file changed. Refresh the library."))
                path.unlink()
            except (OSError, ValueError):
                try:
                    _write(destination.parent, original)
                except (OSError, ValueError):
                    LOG.exception("Could not roll back the recording index after restore failed")
                raise
        except Exception:
            _discard_restore_copy(destination, stamp)
            raise
        _cleanup_trash_folder(folder)


def _cleanup_trash_folder(folder):
    # The media action has completed. Leftover metadata is safe to ignore.
    try:
        (folder / _INDEX).unlink(missing_ok=True)
        folder.rmdir()
    except OSError:
        LOG.debug("Recording trash metadata cleanup failed", exc_info=True)


def delete_trashed(directory, row):
    with _lock_for(directory):
        folder, path = _checked_trash(directory, row)
        path.unlink()
        _cleanup_trash_folder(folder)


def folders(config, *, display_only=False):
    import options
    default = options.recordings_directory_path(config) if display_only else options.get_recordings_dir(config)
    values = [default]
    additional = config.get("recording_library_folders")
    if isinstance(additional, list):
        values.extend(path for path in additional if isinstance(path, str) and "\x00" not in path)
    result = []
    seen = set()
    for path in values:
        if not path.strip():
            continue
        absolute = os.path.abspath(path)
        key = os.path.normcase(absolute if display_only else os.path.realpath(absolute))
        if key not in seen:
            result.append(absolute)
            seen.add(key)
    return result[:20]


def playback_channel(directory, row, active_paths=()):
    path = checked_path(directory, row, active_paths)
    # Including the file signature prevents a replaced file at the same path
    # from inheriting an unrelated resume position.
    source = "local-recording:{0}:{1}".format(row["size"], row["modified_ns"])
    return {"name": row["title"], "kind": "movie", "url": path.as_uri(),
            "provider-id": source, "local-recording": str(path)}


def resolve_resume(key, entries, directories, active_paths=()):
    """Worker-only, exact signature matching, never persisted provider URLs."""
    import playback_resume
    if key not in playback_resume.normalize(entries):
        return None
    for directory in directories:
        try:
            rows = scan(directory, active_paths)
        except OSError:
            continue  # an unavailable folder does not invalidate the others
        for row in rows:
            try:
                channel = playback_channel(directory, row, active_paths)
            except (OSError, ValueError):
                continue  # the file may disappear while scanning another row
            if playback_resume.item_key(channel) == key:
                return channel
    return None


def query_rows(rows, query='', status='', sort='date', descending=True):
    """Pure worker-side filtering and sorting; no disk access or media probes."""
    needle = query.strip().casefold()
    result = [row for row in rows if (not status or row['status'] == status)
              and (not needle or needle in (' '.join(str(row.get(k, '')) for k in
                   ('title', 'channel', 'date', 'directory'))).casefold())]
    def order(row):
        if sort == 'title':
            return row['title'].casefold(), row['path']
        if sort == 'size':
            return row['size'], row['path']
        if sort == 'duration':
            return row['duration'] if row.get('duration') is not None else -1, row['path']
        return row['modified_ns'], row['path']
    return sorted(result, key=order, reverse=descending)
