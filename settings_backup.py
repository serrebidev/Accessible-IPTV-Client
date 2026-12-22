"""Password-encrypted export of the user's IPTV settings."""

import base64
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time

from cryptography.fernet import Fernet, InvalidToken

from i18n import gettext as _

_ITERATIONS = 600_000
_MAX_BACKUP_BYTES = 16 * 1024 * 1024


def _cipher(password: str, salt: bytes) -> Fernet:
    if not password:
        raise ValueError(_("A backup password is required."))
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    return Fernet(base64.urlsafe_b64encode(key))


def export_settings(path: str, config: dict, password: str) -> None:
    salt = os.urandom(16)
    contents = json.dumps(config, ensure_ascii=False).encode("utf-8")
    if len(contents) > _MAX_BACKUP_BYTES:
        raise ValueError(_("Settings are too large to back up."))
    data = {
        "format": "accessible-iptv-settings-v1",
        "salt": base64.b64encode(salt).decode("ascii"),
        "data": _cipher(password, salt).encrypt(contents).decode("ascii"),
    }
    encoded = json.dumps(data).encode("utf-8")
    if len(encoded) > _MAX_BACKUP_BYTES:
        raise ValueError(_("Settings are too large to back up."))
    destination = os.path.abspath(path)
    fd, temp_path = tempfile.mkstemp(dir=os.path.dirname(destination),
                                    prefix=".iptv-backup-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(encoded)
            output.flush()
            os.fsync(output.fileno())
        for attempt in range(5):
            try:
                os.replace(temp_path, destination)
                break
            except PermissionError:
                # Windows refuses while a sync or antivirus tool holds the old backup open.
                if attempt == 4:
                    raise
                time.sleep(0.1)
    finally:
        Path(temp_path).unlink(missing_ok=True)


def import_settings(path: str, password: str) -> dict:
    if os.path.getsize(path) > _MAX_BACKUP_BYTES:
        raise ValueError(_("Backup file is too large."))
    try:
        with open(path, "r", encoding="utf-8") as source:
            data = json.load(source)
    except (OSError, ValueError) as err:
        # A file that is not a backup at all, or not even JSON: the parser's
        # own message ("Expecting value: line 1 column 1") tells the user
        # nothing about what to do next.
        raise ValueError(_("Not an Accessible IPTV settings backup.")) from err
    if not isinstance(data, dict) or data.get("format") != "accessible-iptv-settings-v1":
        raise ValueError(_("Not an Accessible IPTV settings backup."))
    salt_text, token = data.get("salt"), data.get("data")
    if not isinstance(salt_text, str) or not isinstance(token, str):
        raise ValueError(_("Wrong password or damaged backup."))
    try:
        salt = base64.b64decode(salt_text, validate=True)
    except ValueError as err:
        raise ValueError(_("Wrong password or damaged backup.")) from err
    if len(salt) != 16:
        raise ValueError(_("Invalid backup salt."))
    try:
        contents = _cipher(password, salt).decrypt(token.encode("ascii"))
        config = json.loads(contents)
    except (InvalidToken, ValueError) as err:
        raise ValueError(_("Wrong password or damaged backup.")) from err
    if not isinstance(config, dict) or not isinstance(config.get("playlists"), list) or not isinstance(config.get("epgs"), list):
        raise ValueError(_("Backup settings are invalid."))
    return config
