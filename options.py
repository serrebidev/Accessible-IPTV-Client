import os
import sys
import json
import hashlib
import shutil
from dataclasses import dataclass
import datetime
import time
import threading
import ctypes
try:
    import wx  # type: ignore
    _HAS_WX = True
except ModuleNotFoundError:  # wxPython optional for headless helpers
    wx = None  # type: ignore
    _HAS_WX = False
from typing import Dict
import tempfile

from i18n import gettext as _
import logging

LOG = logging.getLogger(__name__)

CONFIG_FILE = "iptvclient.conf"
# One save at a time: the GUI thread and the playlist worker both write, and
# two atomic replaces can land in the wrong order, silently reverting a setting.
_SAVE_LOCK = threading.Lock()
APP_DATA_DIR_NAME = "AccessibleIPTVClient"
LEGACY_APP_DATA_DIR_NAME = "IPTVClient"
WINDOWS_INSTALL_MARKER = ".windows-installed"
WINDOWS_INSTALL_MIGRATION_SENTINEL = ".windows-installed-data-migrated"
EPG_DB_FILE = "epg.db"
EPG_DEBUG_LOG_FILE = "iptvclient_epg_debug.log"
LOG_DIR_NAME = "logs"
DVR_SCHEDULE_FILE = "scheduled_recordings.json"
CACHE_DIR_NAME = "iptv_cache"
_CONFIG_PATH = None  # Path of config last loaded/saved
_IS_WINDOWS = sys.platform.startswith("win")
# The cushion live TV builds up to. Start is prompt anyway: the player opens a live channel on
# internal_player.QUICK_START_SECONDS and lets the rest of the buffer fill at full speed (it
# never plays slower than real time to build one).
# A saved value is an explicit choice and is kept (test_load_config_preserves_explicit_buffer_settings).
DEFAULT_INTERNAL_PLAYER_BUFFER_SECONDS = 25.0
DEFAULT_INTERNAL_PLAYER_MAX_BUFFER_SECONDS = 30.0
DEFAULT_RECORDING_FORMAT = "provider_mkv"
DEFAULT_RECORDING_PRE_PADDING_MINUTES = 0
DEFAULT_RECORDING_POST_PADDING_MINUTES = 2

_WINDOWS_TZ_RESETTER = None
_WINDOWS_TZ_LOCK = threading.Lock()
_WINDOWS_TZ_LAST_REFRESH = 0.0

if _IS_WINDOWS:
    # Prefer the Universal CRT, fall back to legacy msvcrt for older systems.
    for _dll_name in ("ucrtbase", "msvcrt"):
        try:
            _dll = ctypes.CDLL(_dll_name)
        except OSError:
            continue
        resetter = getattr(_dll, "_tzset", None)
        if resetter is not None:
            try:
                resetter.restype = None
            except Exception:
                LOG.debug("<module>: ignored exception", exc_info=True)
            _WINDOWS_TZ_RESETTER = resetter
            break


def _refresh_windows_timezone():
    """Ensure long-running Windows processes pick up DST/offset changes."""
    global _WINDOWS_TZ_LAST_REFRESH
    if _WINDOWS_TZ_RESETTER is None:
        return
    now = time.monotonic()
    if now - _WINDOWS_TZ_LAST_REFRESH < 300:
        return
    with _WINDOWS_TZ_LOCK:
        # Re-check inside the lock to avoid redundant tzset calls.
        now = time.monotonic()
        if now - _WINDOWS_TZ_LAST_REFRESH < 300:
            return
        try:
            _WINDOWS_TZ_RESETTER()
        except Exception:
            return
        _WINDOWS_TZ_LAST_REFRESH = now


def _log_error(message: str):
    """Log errors without requiring a wx.App (headless safe)."""
    text = str(message or "")
    app = None
    if _HAS_WX and hasattr(wx, "GetApp"):
        try:
            app = wx.GetApp()
        except Exception:
            app = None
    if _HAS_WX and app is not None:
        try:
            wx.LogError(text.replace("%", "%%"))
            return
        except Exception:
            LOG.debug("_log_error: ignored exception", exc_info=True)
    sys.stderr.write(f"{text}\n")


def _is_writable_dir(path: str) -> bool:
    try:
        if not os.path.isdir(path):
            return False
        # A fixed name collides: two writers (the GUI thread and the
        # playlist worker) probing the same folder at the same time, and the
        # loser failed to remove its own test file and decided the folder was
        # not writable - which sent the config to a different folder.
        handle, testfile = tempfile.mkstemp(
            dir=path, prefix=".iptvclient_write_test.", suffix=".tmp")
        os.close(handle)
        try:
            os.remove(testfile)
        except OSError:
            # Someone else removed it first; the folder is still writable.
            LOG.debug("save probe file was already gone: %s", testfile, exc_info=True)
        return True
    except Exception:
        return False

def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _macos_bundle_config_path():
    if sys.platform != "darwin" or not getattr(sys, "frozen", False):
        return None
    contents, macos = os.path.split(get_app_dir())
    bundle, name = os.path.split(contents)
    if macos != "MacOS" or name != "Contents" or not bundle.lower().endswith(".app"):
        return None
    return os.path.join(os.path.expanduser("~/Library/Application Support"), APP_DATA_DIR_NAME, CONFIG_FILE)


def get_cwd_dir():
    try:
        return os.getcwd()
    except Exception:
        return None

def _is_windows_platform() -> bool:
    return _IS_WINDOWS or sys.platform.startswith("win")


def _windows_roaming_base() -> str:
    return os.getenv("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")


def _legacy_user_config_dir() -> str:
    if _is_windows_platform():
        return os.path.join(_windows_roaming_base(), LEGACY_APP_DATA_DIR_NAME)
    if sys.platform == "darwin":
        return os.path.join(os.path.expanduser("~/Library/Application Support"), LEGACY_APP_DATA_DIR_NAME)
    return os.path.join(os.getenv("XDG_CONFIG_HOME", os.path.expanduser("~/.config")), LEGACY_APP_DATA_DIR_NAME)


def is_windows_installed_build() -> bool:
    """Return True for an Inno-installed frozen Windows build."""
    if not _is_windows_platform() or not getattr(sys, "frozen", False):
        return False
    try:
        return os.path.exists(os.path.join(get_app_dir(), WINDOWS_INSTALL_MARKER))
    except Exception:
        return False


def is_windows_portable_build() -> bool:
    """Return True for a frozen Windows build that is not installer-managed."""
    return (
        _is_windows_platform()
        and getattr(sys, "frozen", False)
        and not is_windows_installed_build()
    )


def get_user_config_dir(*, create: bool = True):
    """
    Gets the user-specific config directory, creating it when requested.

    Windows deliberately uses the explicit roaming profile folder so installed
    builds keep mutable data out of Program Files and remain stable even before
    wx.App is initialized.
    """
    if _is_windows_platform():
        path = os.path.join(_windows_roaming_base(), APP_DATA_DIR_NAME)
        if not create:
            return path
        try:
            os.makedirs(path, exist_ok=True)
            return path
        except Exception:
            return tempfile.gettempdir()

    app = None
    if _HAS_WX and hasattr(wx, "GetApp"):
        try:
            app = wx.GetApp()
        except Exception:
            app = None
    if _HAS_WX and app is not None:
        try:
            paths = wx.StandardPaths.Get()
            config_dir = paths.GetUserConfigDir()
            if create:
                os.makedirs(config_dir, exist_ok=True)
            return config_dir
        except Exception:
            LOG.debug("get_user_config_dir: ignored exception", exc_info=True)

    if sys.platform == "darwin":
        path = os.path.join(os.path.expanduser("~/Library/Application Support"), LEGACY_APP_DATA_DIR_NAME)
    else:
        path = os.path.join(os.getenv("XDG_CONFIG_HOME", os.path.expanduser("~/.config")), LEGACY_APP_DATA_DIR_NAME)

    if not create:
        return path
    try:
        os.makedirs(path, exist_ok=True)
        return path
    except Exception:
        return tempfile.gettempdir()


def _dedupe_paths(paths):
    unique = []
    seen = set()
    for candidate in paths:
        if candidate and candidate not in seen:
            unique.append(candidate)
            seen.add(candidate)
    return unique


def _copy_file_if_missing(src: str, dest: str) -> None:
    if not src or not dest or not os.path.isfile(src) or os.path.exists(dest):
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copy2(src, dest)


def _copy_tree_if_missing(src: str, dest: str) -> None:
    if not src or not dest or not os.path.isdir(src) or os.path.exists(dest):
        return
    shutil.copytree(src, dest)


def _prepare_windows_installed_data() -> None:
    """Copy legacy mutable files to the per-user installed-build directory."""
    if not is_windows_installed_build():
        return
    user_dir = get_user_config_dir()
    sentinel = os.path.join(user_dir, WINDOWS_INSTALL_MIGRATION_SENTINEL)
    if os.path.exists(sentinel):
        return

    old_user_dir = _legacy_user_config_dir()
    app_dir = get_app_dir()
    cwd = get_cwd_dir()
    config_dest = os.path.join(user_dir, CONFIG_FILE)
    for base in (old_user_dir, app_dir, cwd):
        if base:
            _copy_file_if_missing(os.path.join(base, CONFIG_FILE), config_dest)

    _copy_file_if_missing(
        os.path.join(old_user_dir, DVR_SCHEDULE_FILE),
        os.path.join(user_dir, DVR_SCHEDULE_FILE),
    )

    temp_dir = tempfile.gettempdir()
    for suffix in ("", "-wal", "-shm", "-journal"):
        name = EPG_DB_FILE + suffix
        _copy_file_if_missing(os.path.join(temp_dir, name), os.path.join(user_dir, name))

    _copy_file_if_missing(
        os.path.join(temp_dir, EPG_DEBUG_LOG_FILE),
        os.path.join(user_dir, EPG_DEBUG_LOG_FILE),
    )
    _copy_tree_if_missing(
        os.path.join(temp_dir, CACHE_DIR_NAME),
        os.path.join(user_dir, CACHE_DIR_NAME),
    )

    try:
        with open(sentinel, "w", encoding="utf-8") as handle:
            handle.write("ok\n")
    except Exception:
        LOG.debug("_prepare_windows_installed_data: ignored exception", exc_info=True)


def get_config_read_candidates():
    # The file we would *write* always comes first. Read order and write target
    # used to be derived independently, and on a portable build unpacked into a
    # read-only folder (Program Files, say) they disagreed: the config was read
    # from the app directory but every save landed in %APPDATA%, so renaming a
    # playlist - or any other setting change - looked fine until the next start
    # and then quietly reverted to the stale app-directory copy.
    write_target = _config_write_target(create=False)

    if _is_windows_platform():
        user_config = os.path.join(get_user_config_dir(create=False), CONFIG_FILE)
        app_dir = get_app_dir()
        cwd = get_cwd_dir()
        candidates = []

        if is_windows_portable_build():
            if app_dir:
                candidates.append(os.path.join(app_dir, CONFIG_FILE))
            if cwd:
                candidates.append(os.path.join(cwd, CONFIG_FILE))
            candidates.append(user_config)
            candidates.append(os.path.join(_legacy_user_config_dir(), CONFIG_FILE))
        else:
            candidates.append(user_config)
            if app_dir:
                candidates.append(os.path.join(app_dir, CONFIG_FILE))
            if cwd:
                candidates.append(os.path.join(cwd, CONFIG_FILE))
            candidates.append(os.path.join(_legacy_user_config_dir(), CONFIG_FILE))

        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            candidates.append(os.path.join(sys._MEIPASS, CONFIG_FILE))
        return _dedupe_paths([write_target] + candidates)

    # Revised priority to ensure the app-local config file is honored:
    # 1) App Dir (next to the code/executable)
    # 2) CWD (portable override when explicitly run from that folder)
    # 3) User Config Dir (standard per-user location)
    candidates = []

    app_dir = get_app_dir()
    if app_dir:
        candidates.append(os.path.join(app_dir, CONFIG_FILE))

    cwd = get_cwd_dir()
    if cwd:
        candidates.append(os.path.join(cwd, CONFIG_FILE))

    user_dir = get_user_config_dir(create=False)
    if user_dir:
        candidates.append(os.path.join(user_dir, CONFIG_FILE))

    if _macos_bundle_config_path():
        candidates.append(os.path.join(_legacy_user_config_dir(), CONFIG_FILE))

    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidates.append(os.path.join(sys._MEIPASS, CONFIG_FILE))

    return _dedupe_paths([write_target] + candidates)


def get_config_write_target():
    return _config_write_target(create=True)


def _config_write_target(create: bool = True):
    """Where a save would land. ``create=False`` keeps it side-effect free."""
    global _CONFIG_PATH

    if _is_windows_platform():
        if not is_windows_portable_build():
            return os.path.join(get_user_config_dir(create=create), CONFIG_FILE)

        # Prefer writing back to the file that was loaded (matches the read
        # order), so a config loaded from CWD is not orphaned by creating a
        # fresh app-dir config.
        if _CONFIG_PATH:
            try:
                parent = os.path.dirname(_CONFIG_PATH)
                if parent and _is_writable_dir(parent):
                    return _CONFIG_PATH
            except Exception:
                LOG.debug("get_config_write_target: ignored exception", exc_info=True)

        app_dir = get_app_dir()
        cwd = get_cwd_dir()
        if app_dir:
            if _is_writable_dir(app_dir):
                return os.path.join(app_dir, CONFIG_FILE)
        if cwd:
            if _is_writable_dir(cwd):
                return os.path.join(cwd, CONFIG_FILE)
        return os.path.join(get_user_config_dir(create=create), CONFIG_FILE)

    # Writes inside a signed .app break the resource seal, and replacing the
    # bundle during an upgrade would discard the settings.
    macos_config = _macos_bundle_config_path()
    if macos_config:
        return macos_config

    # Prefer writing back to the file that was loaded, to avoid surprises.
    if _CONFIG_PATH:
        try:
            parent = os.path.dirname(_CONFIG_PATH)
            if parent and _is_writable_dir(parent):
                return _CONFIG_PATH
        except Exception:
            LOG.debug("get_config_write_target: ignored exception", exc_info=True)

    # Otherwise, prefer App Dir, then CWD, then user config dir
    app_dir = get_app_dir()
    if app_dir and _is_writable_dir(app_dir):
        return os.path.join(app_dir, CONFIG_FILE)

    cwd = get_cwd_dir()
    if cwd and _is_writable_dir(cwd):
        return os.path.join(cwd, CONFIG_FILE)

    return os.path.join(get_user_config_dir(create=create), CONFIG_FILE)


def _apply_internal_player_bounds(cfg: Dict) -> None:
    """Coerce internal player buffering settings into valid ranges."""
    max_val = cfg.get("internal_player_max_buffer_seconds", DEFAULT_INTERNAL_PLAYER_MAX_BUFFER_SECONDS)
    try:
        max_val = float(max_val)
    except Exception:
        max_val = DEFAULT_INTERNAL_PLAYER_MAX_BUFFER_SECONDS
    if max_val <= 0:
        max_val = DEFAULT_INTERNAL_PLAYER_MAX_BUFFER_SECONDS
    # The old saved default must leave room for the live cushion to grow.
    if max_val == 18.0:
        max_val = DEFAULT_INTERNAL_PLAYER_MAX_BUFFER_SECONDS
    max_val = min(max_val, 300.0)  # Allow up to 5 mins buffer for stability
    cfg["internal_player_max_buffer_seconds"] = max_val

    base_val = cfg.get("internal_player_buffer_seconds", DEFAULT_INTERNAL_PLAYER_BUFFER_SECONDS)
    try:
        base_val = float(base_val)
    except Exception:
        base_val = DEFAULT_INTERNAL_PLAYER_BUFFER_SECONDS
    if base_val <= 0:
        base_val = DEFAULT_INTERNAL_PLAYER_BUFFER_SECONDS
    if base_val > max_val:
        base_val = max_val
    cfg["internal_player_buffer_seconds"] = base_val

    variant_cap = cfg.get("internal_player_variant_max_mbps", 0.0)
    try:
        variant_cap = float(variant_cap)
    except Exception:
        variant_cap = 0.0
    if variant_cap <= 0.0:
        variant_cap = 0.0
    else:
        variant_cap = max(0.25, min(variant_cap, 500.0))
    cfg["internal_player_variant_max_mbps"] = variant_cap


@dataclass(frozen=True)
class InternalPlayerSettings:
    base_buffer_seconds: float
    max_buffer_seconds: float
    variant_max_mbps: float

    def as_dict(self) -> Dict[str, float]:
        return {
            "internal_player_buffer_seconds": self.base_buffer_seconds,
            "internal_player_max_buffer_seconds": self.max_buffer_seconds,
            "internal_player_variant_max_mbps": self.variant_max_mbps,
        }


ANNOUNCE_EVENT_CATEGORIES = ("playback", "subtitles", "guide")


def normalize_announce_events(cfg: Dict) -> None:
    """Coerce cfg["announce_events"] to one bool per known category.

    Per-event switches beside the global announcement level: a category
    the user turned off stays silent while the others still speak.
    Missing or malformed values fall back to every category on, so an
    old or hand-edited config never silences the app by accident.
    """
    raw = cfg.get("announce_events")
    if not isinstance(raw, dict):
        raw = {}
    cfg["announce_events"] = {
        category: bool(raw.get(category, True))
        for category in ANNOUNCE_EVENT_CATEGORIES
    }


def announce_event_enabled(cfg: Dict, category: str) -> bool:
    """True unless cfg's per-event switches explicitly turn category off."""
    events = cfg.get("announce_events")
    if not isinstance(events, dict):
        return True
    return bool(events.get(category, True))


def resolve_internal_player_settings(cfg: Dict) -> InternalPlayerSettings:
    """
    Normalize internal player buffer/variant settings and sync them back to cfg.
    This keeps a single place that clamps values before they reach the player.
    """
    if cfg is None:
        cfg = {}
    _apply_internal_player_bounds(cfg)
    settings = InternalPlayerSettings(
        base_buffer_seconds=float(cfg["internal_player_buffer_seconds"]),
        max_buffer_seconds=float(cfg["internal_player_max_buffer_seconds"]),
        variant_max_mbps=float(cfg["internal_player_variant_max_mbps"]),
    )
    cfg.update(settings.as_dict())
    return settings

def _normalize_source_lists(cfg: Dict) -> None:
    """Keep the saved source formats accepted by the playlist and guide loaders."""
    for key, allowed in (("playlists", (str, dict)), ("epgs", (str,))):
        entries = cfg.get(key)
        if not isinstance(entries, (list, tuple)):
            entries = ()
        cfg[key] = [entry for entry in entries if isinstance(entry, allowed) and entry]


def load_config() -> Dict:
    global _CONFIG_PATH
    try:
        _prepare_windows_installed_data()
    except Exception as e:
        # A locked legacy file must not stop the app from starting.
        _log_error(f"Failed to migrate data from an older install: {e}")
    default = {
        "playlists": [],
        "epgs": [],
        # The installer bundles libVLC, not VLC; a first run that defaulted to
        # VLC told every user it could not find the player.
        "media_player": "Built-in Player",
        "custom_player_path": "",
        "internal_player_buffer_seconds": DEFAULT_INTERNAL_PLAYER_BUFFER_SECONDS,
        "internal_player_max_buffer_seconds": DEFAULT_INTERNAL_PLAYER_MAX_BUFFER_SECONDS,
        "internal_player_variant_max_mbps": 0.0,
        "minimize_to_tray": False,
        "auto_check_updates": True,
        "epg_enabled": True,
        # Also import the guide a playlist names in its #EXTM3U header
        # (x-tvg-url / url-tvg). EPG Manager > "Also use the guide each
        # playlist links to".
        "use_playlist_epg": True,
        "epg_auto_import_interval_hours": 6.0,
        "playlist_refresh_hours": 3,
        "play_last_channel_at_start": False,
        # "playlist", "name", "number" or "newest" (viewing_tools.SORT_MODES).
        "channel_sort": "playlist",
        # [playlist id, category] pairs left out of the category list.
        "hidden_categories": [],
        # Guide source name key -> minutes its programme times are moved by.
        "epg_time_shifts": {},
        "show_player_on_enter": True,
        "show_channel_url": True,
        "language": "auto",
        "recordings_dir": "",
        "recording_format": DEFAULT_RECORDING_FORMAT,
        # Per-media-type recording preferences (issue #33). Migrated from the
        # legacy single ``recording_format`` on load; see
        # ``migrate_recording_format_prefs``.
        "recording_format_audio": "audio_mp3_v0",
        "recording_format_video": DEFAULT_RECORDING_FORMAT,
        "recording_pre_padding_minutes": DEFAULT_RECORDING_PRE_PADDING_MINUTES,
        "recording_post_padding_minutes": DEFAULT_RECORDING_POST_PADDING_MINUTES,
        "shutdown_after_recordings": False,
        "favorites": [],
        "recent_channels": [],
        "live_buffer_enabled": False,
        "live_buffer_seconds": 600,
        "live_buffer_mib": 512,
        "sleep_fade_seconds": 5,
        "announcement_level": 2,
        "announce_events": {"playback": True, "subtitles": True, "guide": True},
        "shortcuts": {},
        "preferred_audio_tracks": [],
        "prefer_audio_description": False,
        "last_audio_track": "",
        "channel_audio_tracks": {},
        "channel_audio_track_indices": {},
        "equalizer": {"enabled": False, "preset": "Flat",
                      "preamp_db": 0.0, "bands_db": [0.0] * 10},
    }
    resolve_internal_player_settings(default)
    macos_config = _macos_bundle_config_path()
    for p in get_config_read_candidates():
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if not isinstance(data, dict):
                    # Valid JSON of the wrong shape is as unreadable as a
                    # parse error, and the next save would overwrite it.
                    raise ValueError("config is not a JSON object")
                # Ensure all default keys are present. The per-media-type
                # recording preferences are seeded from the legacy single
                # ``recording_format`` by the migration below instead, so
                # an old config's choice is not lost to the new defaults.
                for k, v in default.items():
                    if k in ("recording_format_audio", "recording_format_video"):
                        continue
                    data.setdefault(k, v)
                data["recording_format"] = normalize_recording_format(data.get("recording_format"))
                migrate_recording_format_prefs(data)
                normalize_recording_padding(data)
                normalize_channel_and_audio_settings(data)
                _normalize_source_lists(data)
                try:
                    data["announcement_level"] = max(0, min(3, int(data["announcement_level"])))
                except (TypeError, ValueError, OverflowError):
                    data["announcement_level"] = 2
                normalize_announce_events(data)
                resolve_internal_player_settings(data)
                _CONFIG_PATH = p
                if macos_config and p != macos_config and not os.path.lexists(macos_config):
                    # Preserve the old file so a read-only home or interrupted
                    # migration still lets the next launch recover settings.
                    try:
                        if _write_config(macos_config, data, replace=False):
                            _CONFIG_PATH = macos_config
                    except OSError as e:
                        _log_error(f"Failed to migrate data from an older install: {e}")
                return data
            except Exception as e:
                _log_error(f"Failed to load config from {p}: {e}")
                if macos_config and p != macos_config:
                    continue  # The legacy file is read-only and won't be replaced.
                # Keep the unreadable file: the first save would overwrite it,
                # and the playlists and favourites in it would be gone for good.
                try:
                    kept = p + ".corrupt"
                    shutil.copy2(p, kept)
                    _log_error(f"Kept a copy of the unreadable config at {kept}")
                except Exception:
                    LOG.debug("load_config: could not keep a copy of the unreadable config",
                              exc_info=True)
                # Do not break; try the next candidate location.
    # No config found; remember where a future save should write.
    try:
        _CONFIG_PATH = get_config_write_target()
    except Exception:
        _CONFIG_PATH = None
    normalize_recording_padding(default)
    normalize_channel_and_audio_settings(default)
    return default

def save_config(cfg: Dict):
    with _SAVE_LOCK:
        return _save_config_locked(cfg)


def _save_config_locked(cfg: Dict):
    global _CONFIG_PATH
    cfg["recording_format"] = normalize_recording_format(cfg.get("recording_format"))
    migrate_recording_format_prefs(cfg)
    normalize_recording_padding(cfg)
    normalize_channel_and_audio_settings(cfg)
    _normalize_source_lists(cfg)
    try:
        cfg["announcement_level"] = max(0, min(3, int(cfg.get("announcement_level", 2))))
    except (TypeError, ValueError, OverflowError):
        cfg["announcement_level"] = 2
    normalize_announce_events(cfg)
    resolve_internal_player_settings(cfg)
    path = get_config_write_target()
    try:
        _write_config(path, cfg)
        _CONFIG_PATH = path
        return True
    except Exception as e:
        _log_error(f"Failed to save config to {path}: {e}")
        return False


def _write_config(path, cfg, *, replace=True):
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    # Use a unique temporary file in the same directory for atomic publication.
    handle, temporary = tempfile.mkstemp(
        dir=directory or ".", prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        if replace:
            os.replace(temporary, path)
            temporary = None
        else:
            try:
                os.link(temporary, path)  # Migration never replaces newer settings.
            except FileExistsError:
                return False
        return True
    finally:
        if temporary is not None:
            try:
                os.remove(temporary)
            except OSError:
                LOG.debug("Could not clean up temporary settings file", exc_info=True)


def get_loaded_config_path() -> str:
    """Return the config path most recently loaded or saved, if known."""
    return _CONFIG_PATH or ""

def get_cache_dir():
    if _is_windows_platform():
        cache_dir = os.path.join(get_user_config_dir(), CACHE_DIR_NAME)
    else:
        cache_dir = os.path.join(tempfile.gettempdir(), CACHE_DIR_NAME)
    try:
        os.makedirs(cache_dir, exist_ok=True)
    except OSError:
        # A read-only config folder must not take every playlist refresh down
        # with a raw "Permission denied"; the cache is disposable, so it goes
        # to the temp folder instead.
        LOG.debug("get_cache_dir: %s is not writable, using the temp folder", cache_dir,
                  exc_info=True)
        cache_dir = os.path.join(tempfile.gettempdir(), CACHE_DIR_NAME)
        os.makedirs(cache_dir, exist_ok=True)
    return cache_dir


def get_cache_path_for_url(url):
    h = hashlib.sha1(url.encode("utf-8")).hexdigest()
    return os.path.join(get_cache_dir(), f"{h}.m3u")


def atomic_write_text(path: str, text: str, *, encoding: str = "utf-8") -> None:
    """Replace a text file only after the complete new contents are durable."""
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=directory, prefix=".iptv-write-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding=encoding) as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)


def normalize_recording_format(value) -> str:
    """Clamp a recording-format key to a known preset, defaulting to MKV copy."""
    try:
        from recorder import RECORDING_FORMATS
    except Exception:
        return value if value == DEFAULT_RECORDING_FORMAT else DEFAULT_RECORDING_FORMAT
    if isinstance(value, str) and value in RECORDING_FORMATS:
        return value
    return DEFAULT_RECORDING_FORMAT

def migrate_recording_format_prefs(cfg: Dict) -> None:
    """Split the legacy single ``recording_format`` into per-media-type prefs.

    Delegates to :mod:`media_type` so the rule lives in one place; valid
    stored preferences are never overwritten.
    """
    try:
        from media_type import migrate_recording_format_prefs as _migrate
    except Exception:
        return
    try:
        _migrate(cfg)
    except Exception:
        LOG.debug("migrate_recording_format_prefs: ignored exception", exc_info=True)


def _coerce_padding_minutes(value, default: int) -> int:
    try:
        minutes = int(float(value))
    except Exception:
        minutes = default
    return max(0, min(minutes, 180))

def normalize_recording_padding(cfg: Dict) -> None:
    """Clamp DVR padding settings in minutes."""
    if cfg is None:
        return
    cfg["recording_pre_padding_minutes"] = _coerce_padding_minutes(
        cfg.get("recording_pre_padding_minutes"), DEFAULT_RECORDING_PRE_PADDING_MINUTES)
    cfg["recording_post_padding_minutes"] = _coerce_padding_minutes(
        cfg.get("recording_post_padding_minutes"), DEFAULT_RECORDING_POST_PADDING_MINUTES)

def coerce_string_list(value) -> list:
    """Coerce a stored setting into a clean, ordered, duplicate-free list of strings.

    Hand-edited config files are the reason this exists: a user who writes a bare
    string, a number or a null into ``preferred_audio_tracks`` should get a working
    app and a sane value back, not a crash on the next startup.

    Values must survive ``json.dump``: a ``bytes`` item (libVLC once handed back
    track names as bytes and one got stored here) used to make the *whole*
    ``save_config`` throw, silently discarding every preference change in that
    write. Bytes are decoded instead of dropped, so a track pinned while the
    bug was live is preserved as readable text.
    """
    if value is None:
        return []
    if isinstance(value, str):
        items = value.split(",")
    elif isinstance(value, (list, tuple, set)):
        items = list(value)
    else:
        return []
    out = []
    seen = set()
    for item in items:
        if item is None or isinstance(item, (dict, list, tuple, set)):
            continue
        if isinstance(item, (bytes, bytearray)):
            try:
                item = bytes(item).decode("utf-8", "replace")
            except Exception:
                continue
        text = str(item).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        out.append(text)
    return out


# How many channels keep their own remembered audio track. A 300k-channel
# playlist could otherwise grow the config file without bound; the oldest
# entries are dropped first, so the channels actually being watched stay.
MAX_REMEMBERED_CHANNEL_AUDIO_TRACKS = 500

# A sane upper bound for a track slot index. Real streams carry a handful of
# audio tracks; anything larger is config junk and is discarded.
MAX_AUDIO_TRACKS = 64


def coerce_channel_audio_tracks(value) -> dict:
    """Coerce the per-channel audio-track memory into a clean ``{key: name}`` map.

    Same contract as :func:`coerce_string_list`: a hand-edited or half-written
    config must not crash startup, and every value has to survive
    ``json.dump`` - one ``bytes`` track name in here would otherwise make
    ``save_config`` throw and silently discard the whole config write.
    """
    if not isinstance(value, dict):
        return {}
    out = {}
    for key, name in value.items():
        if not isinstance(key, str) or not key.strip():
            continue
        if isinstance(name, (bytes, bytearray)):
            try:
                name = bytes(name).decode("utf-8", "replace")
            except Exception:
                continue
        if name is None or isinstance(name, (dict, list, tuple, set)):
            continue
        text = str(name).strip()
        if not text:
            continue
        out[key.strip()] = text
    if len(out) > MAX_REMEMBERED_CHANNEL_AUDIO_TRACKS:
        # dicts keep insertion order, and every write re-inserts at the end, so
        # the tail is the recently watched channels.
        keep = list(out.items())[-MAX_REMEMBERED_CHANNEL_AUDIO_TRACKS:]
        out = dict(keep)
    return out


def coerce_channel_audio_track_indices(value) -> dict:
    """Coerce the per-channel audio-track *slot* memory into ``{key: int}``.

    Same contract as :func:`coerce_channel_audio_tracks`: a hand-edited config
    must not crash startup. Indices are clamped to the usable slot range, and
    the map is trimmed to the same budget as the name memory so one cannot
    outlive the other by much.
    """
    if not isinstance(value, dict):
        return {}
    out = {}
    for key, index in value.items():
        if not isinstance(key, str) or not key.strip():
            continue
        if isinstance(index, bool):
            continue
        if isinstance(index, float):
            if not index.is_integer():
                continue
            index = int(index)
        if not isinstance(index, int):
            continue
        if 0 <= index < MAX_AUDIO_TRACKS:
            out[key.strip()] = index
    if len(out) > MAX_REMEMBERED_CHANNEL_AUDIO_TRACKS:
        keep = list(out.items())[-MAX_REMEMBERED_CHANNEL_AUDIO_TRACKS:]
        out = dict(keep)
    return out


def coerce_bool(value, default: bool = False) -> bool:
    """Read a boolean the way a hand-edited config file might have written it."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        text = value.strip().lower()
        if text in ("1", "true", "yes", "on"):
            return True
        if text in ("0", "false", "no", "off", ""):
            return False
    return default


def normalize_channel_and_audio_settings(cfg: Dict) -> None:
    """Clamp the favorites, preferred-audio-track and auto-shutdown settings."""
    if cfg is None:
        return
    import favorite_collections
    import saved_searches
    import named_bookmarks
    import recording_limits
    cfg["recording_connection_limits"] = recording_limits.normalize(cfg.get("recording_connection_limits"))
    cfg["named_playback_bookmarks"] = named_bookmarks.normalize(cfg.get("named_playback_bookmarks"))
    cfg["recordings_dir"] = _configured_recordings_dir(cfg)
    cfg["recording_library_folders"] = coerce_string_list(cfg.get("recording_library_folders"))[:19]
    cfg["prevent_sleep_while_recording"] = coerce_bool(cfg.get("prevent_sleep_while_recording"), True)
    cfg["wake_for_recordings"] = coerce_bool(cfg.get("wake_for_recordings"), False)
    cfg["auto_next_episode"] = coerce_bool(cfg.get("auto_next_episode"), False)
    cfg["play_last_channel_at_start"] = coerce_bool(cfg.get("play_last_channel_at_start"), False)
    cfg["notify_reminder_guide_changes"] = coerce_bool(cfg.get("notify_reminder_guide_changes"), False)
    cfg["notify_recording_guide_changes"] = coerce_bool(cfg.get("notify_recording_guide_changes"), False)
    cfg["favorite_collections"] = favorite_collections.normalize(cfg.get("favorite_collections"))
    cfg["saved_programme_searches"] = saved_searches.normalize(cfg.get("saved_programme_searches"))
    cfg["favorites"] = coerce_string_list(cfg.get("favorites"))
    cfg["preferred_audio_tracks"] = coerce_string_list(cfg.get("preferred_audio_tracks"))
    cfg["channel_audio_tracks"] = coerce_channel_audio_tracks(cfg.get("channel_audio_tracks"))
    cfg["channel_audio_track_indices"] = coerce_channel_audio_track_indices(cfg.get("channel_audio_track_indices"))
    cfg["prefer_audio_description"] = coerce_bool(cfg.get("prefer_audio_description"), False)
    cfg["shutdown_after_recordings"] = coerce_bool(cfg.get("shutdown_after_recordings"), False)
    import equalizer as _equalizer
    cfg["equalizer"] = _equalizer.normalize(cfg.get("equalizer"))


def _windows_videos_dir():
    """Resolve the Windows 'Videos' known folder, falling back to ~/Videos."""
    try:
        # FOLDERID_Videos = {18989B1D-99B5-455B-841C-AB7C74E4DDFC}
        from ctypes import wintypes
        class GUID(ctypes.Structure):
            _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD),
                        ("Data3", wintypes.WORD), ("Data4", ctypes.c_byte * 8)]
        folderid = GUID(0x18989B1D, 0x99B5, 0x455B,
                        (ctypes.c_byte * 8)(0x84, 0x1C, 0xAB, 0x7C, 0x74, 0xE4, 0xDD, 0xFC))
        path_ptr = ctypes.c_void_p()
        res = ctypes.windll.shell32.SHGetKnownFolderPath(
            ctypes.byref(folderid), 0x4000, None, ctypes.byref(path_ptr))
        if res == 0 and path_ptr.value:
            value = ctypes.wstring_at(path_ptr.value)
            ctypes.windll.ole32.CoTaskMemFree(path_ptr)
            return value
    except Exception:
        LOG.debug("_windows_videos_dir: ignored exception", exc_info=True)
    return os.path.join(os.path.expanduser("~"), "Videos")

def _configured_recordings_dir(cfg: Dict) -> str:
    value = (cfg or {}).get("recordings_dir")
    return value.strip() if isinstance(value, str) and "\0" not in value else ""


def recordings_directory_path(cfg: Dict) -> str:
    """Return the configured or default path without opening or creating it."""
    configured = _configured_recordings_dir(cfg)
    if configured:
        # A stored path can carry %VARIABLES% or be relative; used literally, a
        # relative path lands in the install directory.
        target = os.path.abspath(os.path.expandvars(os.path.expanduser(configured)))
    else:
        if _IS_WINDOWS:
            videos = _windows_videos_dir()
        else:
            videos = os.path.join(os.path.expanduser("~"), "Videos")
        target = os.path.join(videos, "Accessible IPTV Recordings")
    return target


def get_recordings_dir(cfg: Dict) -> str:
    """Resolve the directory recordings are written to (creating it)."""
    target = recordings_directory_path(cfg)
    try:
        os.makedirs(target, exist_ok=True)
    except Exception:
        LOG.debug("get_recordings_dir: ignored exception", exc_info=True)
        if _configured_recordings_dir(cfg):
            # The configured folder cannot be created: record somewhere that
            # works rather than let ffmpeg fail with an opaque error.
            return get_recordings_dir({"recordings_dir": ""})
    return target

def get_dvr_schedule_path() -> str:
    """Path to the persistent scheduled-recordings store."""
    return os.path.join(get_user_config_dir(), DVR_SCHEDULE_FILE)


def get_logs_dir() -> str:
    """Return the user-writable folder containing application diagnostic logs."""
    base = get_user_config_dir() if _is_windows_platform() else tempfile.gettempdir()
    path = os.path.join(base, LOG_DIR_NAME)
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        LOG.debug("get_logs_dir: ignored exception", exc_info=True)
    return path


def get_db_path():
    if _is_windows_platform():
        return os.path.join(get_user_config_dir(), EPG_DB_FILE)
    return os.path.join(tempfile.gettempdir(), EPG_DB_FILE)


def get_epg_log_path():
    path = os.path.join(get_logs_dir(), EPG_DEBUG_LOG_FILE)
    # Keep existing diagnostic history visible after introducing the dedicated
    # logs folder. Copy, rather than move, so a failed migration never loses it.
    legacy = os.path.join(
        get_user_config_dir() if _is_windows_platform() else tempfile.gettempdir(),
        EPG_DEBUG_LOG_FILE,
    )
    if legacy != path and os.path.isfile(legacy) and not os.path.exists(path):
        try:
            shutil.copy2(legacy, path)
        except OSError:
            LOG.debug("get_epg_log_path: ignored legacy log copy failure", exc_info=True)
    return path

# Strip from names when canonicalizing (NOT used to detect country)
# Channel-name normalization and country detection used to be duplicated here.
# It now lives in channel_names.py, which playlist.py also uses, so the UI and the
# EPG database can never drift apart on how a channel name is normalized.

def utc_to_local(dt):
    if _IS_WINDOWS:
        _refresh_windows_timezone()
    if dt.tzinfo is None:
        try:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        except Exception:
            dt = dt
    return dt.astimezone()

if _HAS_WX:
    class CustomPlayerDialog(wx.Dialog):  # type: ignore[misc]
        def __init__(self, parent, initial_path):
            super().__init__(parent, title=_("Select Custom Player"))
            self.help_topic = "media-player"
            self.path = initial_path or ""
            sizer = wx.BoxSizer(wx.VERTICAL)
            self.txt = wx.TextCtrl(self, value=self.path)
            browse = wx.Button(self, label=_("Browse..."))
            btns = self.CreateButtonSizer(wx.OK | wx.CANCEL)
            # Stock buttons take wxWidgets' own captions; use the app's (issue #29).
            for button_id, label in ((wx.ID_OK, _("OK")), (wx.ID_CANCEL, _("Cancel"))):
                button = self.FindWindowById(button_id)
                if button:
                    button.SetLabel(label)
            sizer.Add(wx.StaticText(self, label=_("Enter player executable or path:")), 0, wx.ALL, 5)
            sizer.Add(self.txt, 0, wx.EXPAND | wx.ALL, 5)
            sizer.Add(browse, 0, wx.ALL, 5)
            sizer.Add(btns, 0, wx.ALL | wx.ALIGN_RIGHT, 5)
            self.SetSizerAndFit(sizer)
            browse.Bind(wx.EVT_BUTTON, self.on_browse)

        def on_browse(self, _event):
            with wx.FileDialog(self, _("Select Player Executable"), style=wx.FD_OPEN) as dlg:
                if dlg.ShowModal() == wx.ID_OK:
                    self.txt.SetValue(dlg.GetPath())

        def GetPath(self):
            return self.txt.GetValue()
else:
    class CustomPlayerDialog:  # type: ignore[too-many-ancestors]
        def __init__(self, *_args, **_kwargs):
            raise RuntimeError("CustomPlayerDialog requires wxPython. Install wxPython to use this dialog.")

        def GetPath(self):
            return ""
