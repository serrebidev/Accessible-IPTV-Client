import sys

if __name__ == "__main__" and sys.platform == "darwin":
    # The bundled OpenSSL's default CA paths point at the build machine.
    # Use macOS system trust before the app or its libraries create HTTPS contexts.
    import truststore

    truststore.inject_into_ssl()

import copy
import os
import shutil
import json
import tempfile
import urllib.request
import urllib.parse
import sqlite3
import threading
import logging
import math
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple
import wx
import datetime
import re
import platform
import functools
import time
import stat
import subprocess
import hashlib
import concurrent.futures
import live_announce
import responsiveness
# The modal-box guard lives in its own module: the player and the playlist
# dialogs open boxes too, and they cannot import main (main imports them).
from modal_guard import message_box, modal_box_is_open, set_modal_box_closed_hook, show_modal

# The macOS app bundles ffmpeg and libVLC (tools/build_macos.sh). An app opened
# from Finder has no Homebrew on PATH, so point ffmpeg lookups and python-vlc
# at the bundled copies before anything imports them.
if sys.platform == "darwin" and getattr(sys, "frozen", False):
    _bundle = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    os.environ["PATH"] = _bundle + os.pathsep + os.environ.get("PATH", "")
    if os.path.isfile(os.path.join(_bundle, "vlc", "lib", "libvlc.dylib")):
        os.environ.setdefault("PYTHON_VLC_LIB_PATH", os.path.join(_bundle, "vlc", "lib", "libvlc.dylib"))
        os.environ.setdefault("PYTHON_VLC_MODULE_PATH", os.path.join(_bundle, "vlc", "plugins"))

# Child of the rotating-file "EPG" logger configured in playlist.py, so UI/search
# diagnostics land in the same log file and honor the same EPG_DEBUG switch.
LOG = logging.getLogger("EPG.ui")

import wx.adv

import i18n
from i18n import gettext as _
from i18n import N_

from options import (
    load_config, save_config, get_cache_path_for_url, get_cache_dir,
    get_db_path, utc_to_local,
    CustomPlayerDialog, resolve_internal_player_settings, get_app_dir,
    get_recordings_dir, get_dvr_schedule_path, get_logs_dir, get_epg_log_path,
    normalize_recording_format, announce_event_enabled, coerce_channel_audio_tracks,
    coerce_channel_audio_track_indices, MAX_AUDIO_TRACKS,
    is_windows_installed_build, get_user_config_dir, atomic_write_text
)
# Same normalization the EPG database indexes with - importing it from anywhere
# else is how the UI and the database drift apart.
from channel_names import (canonicalize_name, strip_noise_words, id_number_text,
                           numbers_disagree, significant_channel_numbers)
import app_meta
import release_notes
import single_instance
import updater
from playlist import (
    EPGDatabase, EPGManagerDialog, PlaylistManagerDialog,
    epg_database_has_programmes, epg_database_usable_until, epg_tables_present
)
from playlist import (source_name_key, normalize_source_names)
from channel_identity import guide_indexes, match_guide_channel
from providers import (
    XtreamCodesClient, XtreamCodesConfig,
    StalkerPortalClient, StalkerPortalConfig,
    ProviderError, generate_provider_id
)
import vod
import playback_resume
import recording_storage
import channel_preferences
import storage_monitor
from accessible_tools_ui import AccessibleToolsMixin
from planning_ui import PlanningMixin
from personal_tools_ui import PersonalToolsMixin
import full_backup
from resume_dialogs import ContinueWatchingDialog
import account_info
from http_headers import channel_http_headers, merge_headers, split_stream_modifiers
from audio_tracks import (
    active_audio_track_index,
    names_audio_description,
    ordered_preference_keywords,
    select_preferred_audio_track,
)
from external_player import ExternalPlayerLauncher
from subtitle_speech import SubtitleSpeechManager
from subtitle_session import SubtitleSessionController
from app_tts import AppTtsBackend, SpeechResult
import recorder
import recording_outcome
from recorder import format_duration, format_size, parse_ffmpeg_progress, written_size
import media_type
from recorder import audio_stream_label, probe_audio_streams
import catchup_direct
import dvr
import favorites
import programme_reminders
import settings_backup  # noqa: F401
import shortcuts
from client_timeshift import LiveBufferMixin
import power
import user_guide
import viewing_tools
from viewing_tools_ui import ViewingToolsMixin
# Pure helpers live outside this module: the dialogs and the worker code import
# them too, and they must not import main (main imports them).
from catchup_urls import (
    _CATCHUP_RETRY_BASE_DELAY_SECONDS, _CATCHUP_RETRY_MAX_ATTEMPTS,
    _catchup_failure_is_retryable,
    _catchup_wall_clock, _expand_catchup_template, _ffmpeg_error_tag,  # noqa: F401 - tests read it
    _ffmpeg_exit_reason,
    _implicit_catchup_source, _schedule_retry, _shift_catchup_window,
    _xtream_timeshift_url, single_stream_provider_key,
)
from dialog_utils import _bind_report_list_context_menu, _context_row_index, _show_on_taskbar, _window_alive
from playlist_headers import (
    _extinf_name_comma,  # noqa: F401 - tests read main._extinf_name_comma
    _merge_playlist_header_guides,
    _playlist_header_epg_urls,
)
from app_links import (  # noqa: F401 - re-exported: tests and tools read main.*
    PROJECT_FORGEJO_URL, SERREBI_FORGEJO_URL, TELEGRAM_SUPPORT_URL,
)
from channel_widgets import (  # noqa: F401 - tools/smoke_virtual_list_nvda.py reads main.*
    _AccessibleCategoryTree, _VirtualChannelList, _VirtualWhatsOnList,
)
from client_m3u import M3uCacheMixin
from client_epg import EpgRoutingMixin, _now_playing_key
from client_recording import RecordingReportsMixin, _recording_produced_media  # noqa: F401 - tests read main.*
from client_ui import (  # noqa: F401 - re-exported: tests read main.*
    _MAIN_ACCEL_SHOW_PLAYER_ID, UiMixin, _main_window_accelerator_entries,
)
from playlist_index import PlaylistIndex, channel_number
from dialogs_misc import (
    AccessibleAboutDialog, AccountInfoDialog, AudioTrackPreferenceDialog,
    CastDiscoveryDialog, CatchupDialog, ChangelogDialog,
    RecordingPaddingDialog, ShutdownCountdownDialog, WhatsOnNowDialog, report_issue,
)

_INTERNAL_PLAYER_FRAME_CLASS = None
_INTERNAL_PLAYER_IMPORT_ATTEMPTED = False
_INTERNAL_PLAYER_IMPORT_ERROR = None

# The value stored in config["playlist_scope"] (and shown in the scope combo)
# when no single playlist is selected: categories and channels come from every
# loaded playlist.
ALL_PLAYLISTS_SCOPE = ""

def _archive_padding(config, show):
    saved = show.get("schedule_padding") if show.get("from_schedule") else None
    if saved is not None:
        return tuple(max(0, int(value or 0)) for value in saved)
    return (max(0, int(config.get("recording_pre_padding_minutes", 0) or 0)),
            max(0, int(config.get("recording_post_padding_minutes", 2) or 0)))


def _catchup_retry_programme(metadata):
    return {
        "start": metadata.get("programme_start", ""),
        "end": metadata.get("programme_end", ""),
        "from_schedule": bool(metadata.get("from_schedule")),
        "schedule_padding": metadata.get("schedule_padding"),
    }


def _source_scope_id(src) -> str:
    """The stable id that tags a playlist's channels for the scope filter."""
    if isinstance(src, dict):
        return str(src.get("id") or src.get("provider_id") or "")
    if isinstance(src, str) and src.strip():
        return "m3u:" + hashlib.sha256(src.encode("utf-8")).hexdigest()
    return ""


def _scope_includes_channel(ch: Dict[str, str], scope: str) -> bool:
    """True when ``ch`` belongs to the playlist selected by ``scope``.

    The "All playlists" sentinel accepts everything, including legacy channels
    that never got a playlist tag. A specific scope requires the tag to match,
    so an untagged channel (a pre-existing cache, or a source without an id)
    stays out of a single playlist's view instead of leaking into it.
    """
    if scope == ALL_PLAYLISTS_SCOPE:
        return True
    return bool(ch.get("playlist-id")) and ch.get("playlist-id") == scope


def _scoped_channels(channels, scope: str):
    """The channels of ``channels`` that belong to playlist ``scope``."""
    if scope == ALL_PLAYLISTS_SCOPE:
        return channels
    return [ch for ch in channels if _scope_includes_channel(ch, scope)]


def search_rank(name: str, query: str) -> tuple:
    """Sort key for channel search hits: the exact name, then names where the query starts a
    word, then any match; shorter names first. "challenge" lists Challenge and The Challenge
    before "PEACOCK 03 Breeders Cup Challenge ..." event slots. sort() is stable, so ties keep
    playlist order."""
    name = name.lower().strip()
    if name == query:
        return (0, 0)
    word_start = re.search(r"(?<![a-z0-9])" + re.escape(query), name) is not None
    return (1 if word_start else 2, len(name))


def _client_pid_scope(pid: str, scope: str) -> bool:
    """Whether a provider client id belongs to the playlist scope.

    A provider id embeds the source's stable id; matching by containment keeps
    this tolerant of the wrapper formats without needing a second registry.
    """
    if not scope:
        return True
    return scope in str(pid or "")


def _tagged_sources(sources) -> list:
    """The playlist sources that carry a stable id, in the order given.

    Sources without one are hidden from the scope picker: selecting them would
    promise "only this playlist" and then deliver everything.
    """
    return [src for src in (sources or [])
            if _source_scope_id(src)]


def _scope_for_combo_selection(sources, sel: int) -> str:
    tagged = _tagged_sources(sources)
    if 0 < sel <= len(tagged):
        return _source_scope_id(tagged[sel - 1])
    return ALL_PLAYLISTS_SCOPE


class _RecordingPlayerHandoff(NamedTuple):
    frame: object
    generation: int
    shown: bool
    stopped: object
    url: str
    portal_version: Optional[int]
    launch_generation: int


_MODAL_BOX_DEPTH = 0
_MODAL_BOX_CLOSED_HOOK = None


def _wait_for_player_stop(stopped) -> None:
    """Block (off the GUI thread) until the built-in player's stop has run.

    No timeout: carrying on while libVLC still holds the connection is the
    overlap a one-stream provider refuses. The stop never raises, and teardown
    lets queued stops run rather than cancelling them."""
    if stopped is None:
        return
    try:
        stopped.result()
    except Exception:
        LOG.debug("_wait_for_player_stop: ignored exception", exc_info=True)


def _message_box_owner(parent, frame):
    """The window a box belongs to, or None when that window is gone.

    A queued box can outlive the window it was raised for: the built-in
    player can be closed while its box waits behind another one. A destroyed
    wx object raises on every call, so the owner is probed before it is handed
    to wx.
    """
    if parent is not None and _window_alive(parent) and parent.IsShown():
        return parent
    return frame if _window_alive(frame) else None


def _modal_dialog_is_open() -> bool:
    """True while any wx dialog is running modally."""
    try:
        return any(isinstance(window, wx.Dialog) and window.IsModal()
                   for window in wx.GetTopLevelWindows())
    except Exception:
        return False


class InternalPlayerUnavailableError(RuntimeError):
    """Raised when the built-in VLC player cannot be loaded."""


class UserGuideDialog(wx.Dialog):
    """The offline User Guide: its table of contents, the text, and Find.

    The whole guide sits in one read-only rich-edit box, so a screen reader can
    read straight through it and the arrow keys, selection and copying behave
    as in any document. Topics is the table of contents: arrowing through it
    moves the text to that section without taking focus away, and Enter goes
    into the text. TE_RICH2 matters here: its caret positions are Python string
    offsets, which is what section starts and Find results are. A plain EDIT
    control counts every line break twice and lands each jump a little early.
    """

    help_topic = user_guide.HELP_TOPIC

    def __init__(self, parent, topic: str = "", language: Optional[str] = None):
        super().__init__(
            parent,
            title=_("User Guide"),
            size=(820, 580),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER | wx.MAXIMIZE_BOX,
        )
        # OSError when not even the English guide is installed; the caller says so.
        self.guide, section = user_guide.open_topic(language or i18n.resolved_language(), topic)
        self._folded_text = self._fold(self.guide.text)
        panel = wx.Panel(self)

        # Each label is created immediately before its control: on MSW that
        # adjacent static text is what names a list or edit box aloud.
        topics_label = wx.StaticText(panel, label=_("Topics"))
        self.topics_list = wx.ListBox(
            panel, choices=[s.title for s in self.guide.sections], style=wx.LB_SINGLE)
        self.topics_list.SetName(_("Topics"))
        text_label = wx.StaticText(panel, label=_("Guide text"))
        self.text = wx.TextCtrl(
            panel, value=self.guide.text,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
        self.text.SetName(_("Guide text"))
        find_label = wx.StaticText(panel, label=_("Find"))
        self.find_box = wx.TextCtrl(panel)
        self.find_box.SetName(_("Find"))
        self.find_btn = wx.Button(panel, label=_("Find Next"))
        self.close_btn = wx.Button(panel, id=wx.ID_CANCEL, label=_("Close"))

        left = wx.BoxSizer(wx.VERTICAL)
        left.Add(topics_label, 0, wx.BOTTOM, 4)
        left.Add(self.topics_list, 1, wx.EXPAND)
        right = wx.BoxSizer(wx.VERTICAL)
        right.Add(text_label, 0, wx.BOTTOM, 4)
        right.Add(self.text, 1, wx.EXPAND)
        body = wx.BoxSizer(wx.HORIZONTAL)
        body.Add(left, 1, wx.EXPAND | wx.RIGHT, 10)
        body.Add(right, 3, wx.EXPAND)
        bottom = wx.BoxSizer(wx.HORIZONTAL)
        bottom.Add(find_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
        bottom.Add(self.find_box, 1, wx.ALIGN_CENTER_VERTICAL)
        bottom.Add(self.find_btn, 0, wx.LEFT, 6)
        bottom.Add(self.close_btn, 0, wx.LEFT, 24)
        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(body, 1, wx.EXPAND | wx.ALL, 10)
        layout.Add(bottom, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        panel.SetSizer(layout)
        self.SetMinSize((520, 380))
        self.CentreOnParent()

        self.topics_list.Bind(wx.EVT_LISTBOX, self._on_topic_highlighted)
        self.topics_list.Bind(wx.EVT_LISTBOX_DCLICK, lambda _event: self._enter_selected_topic())
        # EVT_CHAR_HOOK: a dialog takes Enter before a list's key-down sees it.
        self.topics_list.Bind(wx.EVT_CHAR_HOOK, self._on_topics_key)
        self.topics_list.Bind(wx.EVT_SET_FOCUS, self._on_topics_focus)
        self.find_btn.Bind(wx.EVT_BUTTON, lambda _event: self.find(forward=True))
        self.close_btn.Bind(wx.EVT_BUTTON, lambda _event: self._finish())
        self.Bind(wx.EVT_CLOSE, lambda _event: self._finish())
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self.SetEscapeId(wx.ID_CANCEL)

        self._show_section(section, focus=False)
        # wxMSW gives a new dialog's focus to its first control once the modal
        # loop is running, so a SetFocus made here would not last.
        wx.CallAfter(self._focus_text)

    def _fold(self, text: str) -> str:
        """Lower-case ``text`` without changing its length, so Find offsets stay exact."""
        if self.guide.language == "tr":
            text = text.translate(str.maketrans({"I": "ı", "İ": "i"}))
        # str.lower() can lengthen a string (a Turkish dotted capital I becomes
        # two code points), which would shift every match after it.
        return "".join(ch.lower() if len(ch.lower()) == 1 else ch for ch in text)

    def _focus_text(self) -> None:
        if not self:
            return
        self.text.SetFocus()

    def _selected_section(self) -> Optional[user_guide.Section]:
        index = self.topics_list.GetSelection()
        if 0 <= index < len(self.guide.sections):
            return self.guide.sections[index]
        return None

    def _show_section(self, section: Optional[user_guide.Section], focus: bool) -> None:
        """Put the caret on the heading of ``section``, scrolled to the top."""
        if section is None:
            return
        try:
            index = self.guide.sections.index(section)
        except ValueError:
            index = wx.NOT_FOUND
        if index != wx.NOT_FOUND and self.topics_list.GetSelection() != index:
            self.topics_list.SetSelection(index)
        self.text.SetInsertionPoint(section.start)
        self.text.ShowPosition(section.start)
        if focus:
            self.text.SetFocus()

    def show_topic(self, topic: str) -> None:
        """Jump to ``topic`` (the start of the guide when this language lacks it)."""
        section = self.guide.find(topic) or (self.guide.sections[0] if self.guide.sections else None)
        self._show_section(section, focus=True)

    def _on_topic_highlighted(self, _event) -> None:
        # Arrowing through Topics only moves the text; focus stays in the list
        # so the next topic can be heard. Enter (or Tab) goes into the text.
        self._show_section(self._selected_section(), focus=False)

    def _enter_selected_topic(self) -> None:
        self._show_section(self._selected_section(), focus=True)

    def _on_topics_key(self, event) -> None:
        if event.GetKeyCode() in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self._enter_selected_topic()
            return
        event.Skip()

    def _on_topics_focus(self, event) -> None:
        # Back in Topics after reading on: highlight the section the caret is in.
        self._sync_topic_to_caret()
        event.Skip()

    def _sync_topic_to_caret(self) -> None:
        section = self.guide.section_at(self.text.GetSelection()[0])
        if section is None:
            return
        index = self.guide.sections.index(section)
        if self.topics_list.GetSelection() != index:
            self.topics_list.SetSelection(index)

    def find(self, forward: bool = True) -> bool:
        """Select the next (or previous) match of the Find text, wrapping round."""
        query = self.find_box.GetValue().strip()
        needle = self._fold(query)
        if not needle:
            self.find_box.SetFocus()
            return False
        start, end = self.text.GetSelection()
        if forward:
            index = self._folded_text.find(needle, end)
            if index == -1:
                index = self._folded_text.find(needle)
        else:
            index = self._folded_text.rfind(needle, 0, start)
            if index == -1:
                index = self._folded_text.rfind(needle)
        if index == -1:
            message_box(_("Cannot find \"{text}\".").format(text=query), _("User Guide"),
                        wx.OK | wx.ICON_INFORMATION, self)
            return False
        self.text.SetFocus()
        self.text.SetSelection(index, index + len(needle))
        self.text.ShowPosition(index)
        self._sync_topic_to_caret()
        return True

    def _on_char_hook(self, event) -> None:
        key = event.GetKeyCode()
        modifiers = event.GetModifiers()
        if key == ord("F") and modifiers == wx.MOD_CONTROL:
            self.find_box.SetFocus()
            self.find_box.SelectAll()
            return
        if key == wx.WXK_F3 and modifiers in (wx.MOD_NONE, wx.MOD_SHIFT):
            self.find(forward=not event.ShiftDown())
            return
        if (key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER)
                and wx.Window.FindFocus() is self.find_box):
            self.find(forward=True)
            return
        event.Skip()

    def _finish(self) -> None:
        if self.IsModal():
            self.EndModal(wx.ID_CANCEL)
        else:
            self.Destroy()


# The guide window on screen, so F1 inside it moves it instead of opening another.
_OPEN_USER_GUIDE: Optional[UserGuideDialog] = None
_LAST_HELP_REQUEST = 0.0
# One F1 press reaches us twice on Windows: as a key (the app-wide char hook)
# and as WM_HELP (wx.EVT_HELP). Whichever comes first answers it.
_HELP_REPEAT_SECONDS = 0.5


def show_user_guide(parent=None, topic: str = "") -> None:
    """Open the User Guide at ``topic``, or move the open one there."""
    global _OPEN_USER_GUIDE
    if _OPEN_USER_GUIDE is not None:
        try:
            _OPEN_USER_GUIDE.show_topic(topic or user_guide.HELP_TOPIC)
            _OPEN_USER_GUIDE.Raise()
            return
        except RuntimeError:
            LOG.debug("show_user_guide: the open guide is gone", exc_info=True)
            _OPEN_USER_GUIDE = None
    try:
        dlg = UserGuideDialog(parent, topic)
    except OSError as exc:
        LOG.warning("The user guide could not be opened: %s", exc)
        message_box(_("The user guide could not be opened: {error}").format(error=exc),
                    _("User Guide"), wx.OK | wx.ICON_ERROR, parent)
        return
    _OPEN_USER_GUIDE = dlg
    try:
        dlg.ShowModal()
    finally:
        _OPEN_USER_GUIDE = None
        dlg.Destroy()


def _help_parent(window):
    """The window the guide opens over: where F1 was pressed, when it can host it.

    Download progress windows and the shutdown countdown destroy themselves,
    which would take a guide opened over them down mid-read, so those hand the
    guide to the main window. A hidden owner would hide the guide with it.
    """
    try:
        top = wx.GetTopLevelParent(window) if window is not None else None
        if top is not None and top.IsShown() and getattr(top, "can_host_help", True):
            return top
        app = wx.GetApp()
        main = app.GetTopWindow() if isinstance(app, wx.App) else None
        if main is not None and main.IsShown():
            return main
    except (RuntimeError, TypeError):
        LOG.debug("_help_parent: no usable window", exc_info=True)
    return None


def request_context_help(window=None, menu_item_id: Optional[int] = None) -> bool:
    """F1: open the guide at the section about ``window`` or a menu item on it.

    Returns False when the request was dropped: the second half of one F1
    press, or a message box on screen (a modal opened inside a box's own loop
    leaves the main window disabled; see message_box).
    """
    global _LAST_HELP_REQUEST
    now = time.monotonic()
    if now - _LAST_HELP_REQUEST < _HELP_REPEAT_SECONDS or modal_box_is_open():
        return False
    _LAST_HELP_REQUEST = now
    topic = None
    if menu_item_id is not None:
        topic = user_guide.topic_for_menu_item(window, menu_item_id)
    if not topic:
        topic = user_guide.topic_for_window(window)
    if menu_item_id is not None:
        # A menu is open, and it has to be closed from outside this WM_HELP
        # handler: a popup menu ignores EndMenu called from inside it, keeps
        # the keyboard, and the guide opens underneath it where Escape and
        # every other key go to the menu instead.
        wx.CallAfter(_end_menu_then_show, _help_parent(window), topic)
    else:
        wx.CallAfter(show_user_guide, _help_parent(window), topic)
    return True


_MENU_WAIT_TRIES = 40  # 50 ms apart: two seconds at most


def _menu_mode_active() -> bool:
    """True while Windows has this thread in a menu (menu bar or popup)."""
    if not sys.platform.startswith("win"):
        return False
    try:
        import ctypes
        from ctypes import wintypes

        class GUITHREADINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.DWORD), ("flags", wintypes.DWORD),
                ("hwndActive", wintypes.HWND), ("hwndFocus", wintypes.HWND),
                ("hwndCapture", wintypes.HWND), ("hwndMenuOwner", wintypes.HWND),
                ("hwndMoveSize", wintypes.HWND), ("hwndCaret", wintypes.HWND),
                ("rcCaret", wintypes.RECT),
            ]

        info = GUITHREADINFO()
        info.cbSize = ctypes.sizeof(info)
        thread_id = ctypes.windll.kernel32.GetCurrentThreadId()
        if not ctypes.windll.user32.GetGUIThreadInfo(thread_id, ctypes.byref(info)):
            return False
        return bool(info.flags & (0x4 | 0x10))  # GUI_INMENUMODE | GUI_POPUPMENUMODE
    except Exception:
        LOG.debug("_menu_mode_active: ignored exception", exc_info=True)
        return False


def _close_open_menu() -> None:
    """End the menu F1 was pressed in, so the guide does not open underneath it."""
    if not sys.platform.startswith("win"):
        return
    try:
        import ctypes

        ctypes.windll.user32.EndMenu()
    except Exception:
        LOG.debug("_close_open_menu: ignored exception", exc_info=True)


def _end_menu_then_show(parent, topic: str) -> None:
    _close_open_menu()
    _show_when_menus_closed(parent, topic)


def _show_when_menus_closed(parent, topic: str, tries: int = 0) -> None:
    """Open the guide once the menu loop is over; opened inside it, it never gets the keyboard."""
    if _menu_mode_active() and tries < _MENU_WAIT_TRIES:
        wx.CallLater(50, _show_when_menus_closed, parent, topic, tries + 1)
        return
    show_user_guide(parent, topic)


def _on_app_char_hook(event) -> None:
    # Last stop of every key press nobody handled, in any window of the app.
    if event.GetKeyCode() == wx.WXK_F1 and not event.HasAnyModifiers():
        request_context_help(wx.Window.FindFocus())
        return
    event.Skip()


def _on_app_help(event) -> None:
    # Windows sends WM_HELP for F1: to the focused control (the event's id is
    # its own), or, with a menu open, to the menu's window carrying the
    # highlighted item's id. Linux never sends it; the char hook covers F1 there.
    window = event.GetEventObject()
    item_id = None
    try:
        if window is not None and event.GetId() != window.GetId():
            item_id = event.GetId()
    except RuntimeError:
        LOG.debug("_on_app_help: window is gone", exc_info=True)
        window = None
    request_context_help(window if window is not None else wx.Window.FindFocus(), item_id)


def install_help_hooks(app) -> None:
    """Make F1 open context help anywhere in the app (idempotent)."""
    if app is None or getattr(app, "_user_guide_hooks_installed", False):
        return
    setattr(app, "_user_guide_hooks_installed", True)
    app.Bind(wx.EVT_CHAR_HOOK, _on_app_char_hook)
    app.Bind(wx.EVT_HELP, _on_app_help)


def _load_internal_player_frame_class():
    global _INTERNAL_PLAYER_FRAME_CLASS
    global _INTERNAL_PLAYER_IMPORT_ATTEMPTED
    global _INTERNAL_PLAYER_IMPORT_ERROR

    if not _INTERNAL_PLAYER_IMPORT_ATTEMPTED:
        _INTERNAL_PLAYER_IMPORT_ATTEMPTED = True
        try:
            from internal_player import (  # type: ignore
                InternalPlayerFrame as frame_class,
                _VLC_IMPORT_ERROR as vlc_import_error,
            )
        except Exception as exc:  # pragma: no cover - import guard
            _INTERNAL_PLAYER_IMPORT_ERROR = exc
            _INTERNAL_PLAYER_FRAME_CLASS = None
        else:
            _INTERNAL_PLAYER_FRAME_CLASS = frame_class
            _INTERNAL_PLAYER_IMPORT_ERROR = vlc_import_error

    if _INTERNAL_PLAYER_FRAME_CLASS is None:
        detail = _INTERNAL_PLAYER_IMPORT_ERROR or _("Built-in player is unavailable.")
        raise InternalPlayerUnavailableError(str(detail))
    return _INTERNAL_PLAYER_FRAME_CLASS


_AUTO_UPDATE_DELAY_AFTER_PLAYLIST_MS = 5000
_AUTO_UPDATE_CHECK_INTERVAL_MS = 60 * 60 * 1000  # hourly
_AUTO_UPDATE_HTTP_TIMEOUT_SECONDS = 5.0
_MANUAL_UPDATE_HTTP_TIMEOUT_SECONDS = 15.0
# How long the progress dialog stays up saying the app is about to close
# for the installer, so a screen reader has time to speak it. Must stay
# well inside the 30 seconds update_helper.ps1 waits before killing us.
_UPDATE_HANDOFF_LINGER_MS = 2500
_UPDATE_HANDOFF_MAX_WAIT_SECONDS = 15.0
_UPDATE_HANDOFF_POLL_MS = 250
# How long to hold the app's own progress dialog open waiting for the update
# helper to report that its status window is showing, and how often to look.
_UPDATE_HANDOFF_MAX_WAIT_SECONDS = 15.0
_UPDATE_HANDOFF_POLL_MS = 250

# How far ahead View EPG looks. It starts at the programme on air now: finished
# programmes are what Catch-up is for, and cannot be recorded any more.
_CHANNEL_EPG_HORIZON = datetime.timedelta(days=7)


def _local_hhmm(utc_stamp: str) -> str:
    """Local "HH:MM" for an XMLTV UTC "YYYYMMDDHHMMSS" stamp.

    The row labels format two stamps for every guide channel each minute,
    and strptime plus astimezone cost ~15 s per pass on a large guide. Most
    programmes share a handful of start times, so the result is cached; the
    offset is part of the key so a time zone change is still picked up.
    """
    return _local_hhmm_cached(utc_stamp, time.timezone, time.altzone)


@functools.lru_cache(maxsize=8192)
def _local_hhmm_cached(utc_stamp: str, _timezone: int, _altzone: int) -> str:
    stamp = datetime.datetime.strptime(utc_stamp, "%Y%m%d%H%M%S")
    return utc_to_local(stamp.replace(tzinfo=datetime.timezone.utc)).strftime("%H:%M")





def set_linux_env():
    if platform.system() != "Linux":
        return

    os.environ["UBUNTU_MENUPROXY"] = "0"
    distro = "unknown"
    try:
        with open("/etc/os-release") as f:
            os_release = f.read().lower()
        if "ubuntu" in os_release:
            distro = "ubuntu"
        elif "debian" in os_release:
            distro = "debian"
        elif "arch" in os_release and "manjaro" not in os_release:
            distro = "arch"
        elif "manjaro" in os_release:
            distro = "manjaro"
        elif "fedora" in os_release:
            distro = "fedora"
        elif "centos" in os_release:
            distro = "centos"
        elif "rhel" in os_release or "red hat" in os_release:
            distro = "rhel"
        elif "opensuse" in os_release or "suse" in os_release:
            distro = "opensuse"
        elif "mint" in os_release:
            distro = "mint"
        elif "pop" in os_release and "pop_os" in os_release:
            distro = "popos"
    except Exception:
        LOG.debug("set_linux_env: ignored exception", exc_info=True)

    os.environ["MYAPP_DISTRO"] = distro

    if distro == "ubuntu":
        os.environ["UBUNTU_MENUPROXY"] = "0"
        os.environ["GTK_MODULES"] = os.environ.get("GTK_MODULES", "")
    elif distro == "debian":
        os.environ["GTK_OVERLAY_SCROLLING"] = "0"
    elif distro == "arch":
        os.environ["NO_AT_BRIDGE"] = "0"
    elif distro == "manjaro":
        os.environ["NO_AT_BRIDGE"] = "0"
    elif distro == "fedora":
        os.environ["GTK_USE_PORTAL"] = "1"
    elif distro == "centos":
        os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    elif distro == "rhel":
        os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    elif distro == "opensuse":
        os.environ["XDG_CURRENT_DESKTOP"] = os.environ.get("XDG_CURRENT_DESKTOP", "KDE")
    elif distro == "mint":
        os.environ["XDG_CURRENT_DESKTOP"] = os.environ.get("XDG_CURRENT_DESKTOP", "X-Cinnamon")
    elif distro == "popos":
        os.environ["GDK_BACKEND"] = os.environ.get("GDK_BACKEND", "x11")

def _lower_current_thread_priority():
    """Best-effort: drop the OS scheduling priority of the *calling* thread only.

    Used by the background EPG import worker so a long (tens-of-minutes) import
    competes less aggressively with the UI thread and other apps, without
    touching the whole process's priority class (which would also throttle the UI
    thread). Windows-only; a harmless no-op everywhere else or if the call fails.

    Uses THREAD_MODE_BACKGROUND_BEGIN rather than a plain CPU-priority drop: a
    multi-gigabyte EPG import is dominated by disk writes and page-cache churn,
    and CPU priority alone leaves the import free to saturate the disk and evict
    the UI's working set. Background mode lowers CPU, disk-I/O, *and* memory
    priority together, which is what actually keeps the interface (and NVDA)
    responsive while an import is running.
    """
    if platform.system() != "Windows":
        return
    try:
        import ctypes
        from ctypes import wintypes
        THREAD_MODE_BACKGROUND_BEGIN = 0x00010000
        THREAD_PRIORITY_LOWEST = -2
        kernel32 = ctypes.windll.kernel32
        # GetCurrentThread() returns a pseudo-HANDLE (pointer-sized). Without explicit
        # argtypes/restype, ctypes' default 32-bit c_int marshaling can mangle it on
        # 64-bit Python, silently turning this into a no-op.
        kernel32.GetCurrentThread.restype = wintypes.HANDLE
        kernel32.SetThreadPriority.argtypes = [wintypes.HANDLE, ctypes.c_int]
        kernel32.SetThreadPriority.restype = wintypes.BOOL
        # THREAD_MODE_BACKGROUND_BEGIN is only valid on the current thread's
        # pseudo-handle, which is exactly how it is used here.
        if not kernel32.SetThreadPriority(kernel32.GetCurrentThread(), THREAD_MODE_BACKGROUND_BEGIN):
            kernel32.SetThreadPriority(kernel32.GetCurrentThread(), THREAD_PRIORITY_LOWEST)
    except Exception:
        LOG.debug("_lower_current_thread_priority: ignored exception", exc_info=True)

class TrayIcon(wx.adv.TaskBarIcon):
    TBMENU_RESTORE = wx.NewIdRef()
    TBMENU_EXIT = wx.NewIdRef()
    TBMENU_PLAYER_SHOW = wx.NewIdRef()
    TBMENU_PLAYER_TOGGLE = wx.NewIdRef()
    TBMENU_PLAYER_STOP = wx.NewIdRef()
    TBMENU_CAST = wx.NewIdRef()
    TBMENU_RECORD_STOP = wx.NewIdRef()

    def __init__(self, parent, on_restore, on_exit, *, on_player_show=None, on_player_toggle=None, on_player_stop=None, on_cast=None, on_record_stop=None):
        super().__init__()
        self.parent = parent
        self.on_restore = on_restore
        self.on_exit = on_exit
        self.on_player_show = on_player_show
        self.on_player_toggle = on_player_toggle
        self.on_player_stop = on_player_stop
        self.on_cast = on_cast
        self.on_record_stop = on_record_stop
        self._sni = self._start_sni() if sys.platform.startswith("linux") else None
        self.Bind(wx.adv.EVT_TASKBAR_LEFT_DCLICK, self.on_taskbar_activate)
        self.Bind(wx.adv.EVT_TASKBAR_LEFT_UP, self.on_taskbar_activate)
        self.Bind(wx.EVT_MENU, self.on_menu_select)
        self.set_icon()

    def _start_sni(self):
        # Linux: a StatusNotifierItem instead of the wx GtkStatusIcon,
        # which panels expose to screen readers as a nameless icon with
        # no action (see sni_tray.py). None leaves the wx icon as fallback.
        try:
            from sni_tray import SniTray, argb_pixmap
        except Exception:
            return None
        image = wx.ArtProvider.GetBitmap(
            wx.ART_INFORMATION, wx.ART_TOOLBAR, (16, 16)).ConvertToImage()
        pixmap = argb_pixmap(
            image.GetWidth(), image.GetHeight(), image.GetData(),
            image.GetAlpha() if image.HasAlpha() else None)
        sni = SniTray(
            app_id="accessible-iptv",
            title="Accessible IPTV Client",
            tooltip="Accessible IPTV Client",
            icon_pixmaps=[pixmap],
            menu_provider=self._sni_menu,
            on_activate=lambda: wx.CallLater(50, self.on_restore),
            on_select=self._sni_select,
            post=wx.CallAfter,
        )
        return sni if sni.start() else None

    def _sni_menu(self):
        # The same items as CreatePopupMenu, as dbusmenu data, the
        # player controls enabled under the same has-media rule.
        has_media = getattr(self.parent, "_internal_player_has_media", None)
        loaded = bool(has_media()) if callable(has_media) else True
        controls = [
            {"key": "player_show", "label": _("Show Player"), "enabled": loaded},
            {"key": "player_toggle", "label": _("Play/Pause"), "enabled": loaded},
            {"key": "player_stop", "label": _("Stop"), "enabled": loaded},
            {"type": "separator"},
            {"key": "cast", "label": _("Cast / Connect..."), "enabled": loaded},
        ]
        items = [
            {"key": "restore", "label": _("Restore")},
            {"key": "player", "label": _("Player Controls"), "children": controls},
        ]
        if self.on_record_stop is not None and self.parent and self.parent.recorder.has_active():
            items.append({"key": "record_stop", "label": _("Stop Recording(s)")})
        items.append({"type": "separator"})
        items.append({"key": "exit", "label": _("Exit")})
        return items

    def _sni_select(self, key):
        callbacks = {
            "restore": self.on_restore,
            "player_show": self.on_player_show,
            "player_toggle": self.on_player_toggle,
            "player_stop": self.on_player_stop,
            "cast": self.on_cast,
            "record_stop": self.on_record_stop,
            "exit": self.on_exit,
        }
        callback = callbacks.get(key)
        if callback:
            callback()

    def is_available(self):
        if self._sni is not None:
            return self._sni.is_available()
        return self.IsIconInstalled()

    def dispose(self):
        if self._sni is not None:
            self._sni.dispose()
            self._sni = None
        else:
            self.RemoveIcon()
        self.Destroy()

    def set_icon(self):
        if self._sni is not None:
            return
        icon = wx.Icon(wx.ArtProvider.GetBitmap(wx.ART_INFORMATION, wx.ART_TOOLBAR, (16, 16)))
        self.SetIcon(icon, "Accessible IPTV Client")

    def CreatePopupMenu(self):
        menu = wx.Menu()
        menu.Append(self.TBMENU_RESTORE, _("Restore"))
        player_menu = wx.Menu()
        player_items = (
            player_menu.Append(self.TBMENU_PLAYER_SHOW, _("Show Player")),
            player_menu.Append(self.TBMENU_PLAYER_TOGGLE, _("Play/Pause")),
            player_menu.Append(self.TBMENU_PLAYER_STOP, _("Stop")),
        )
        player_menu.AppendSeparator()
        player_items += (player_menu.Append(self.TBMENU_CAST, _("Cast / Connect...")),)
        # Same rule as the menu bar's Player menu: with nothing loaded in the
        # built-in player there is nothing for these to act on.
        has_media = getattr(self.parent, "_internal_player_has_media", None)
        loaded = bool(has_media()) if callable(has_media) else True
        for item in player_items:
            item.Enable(loaded)
        menu.AppendSubMenu(player_menu, _("Player Controls"))
        if self.on_record_stop is not None and self.parent and self.parent.recorder.has_active():
            menu.Append(self.TBMENU_RECORD_STOP, _("Stop Recording(s)"))
        menu.AppendSeparator()
        menu.Append(self.TBMENU_EXIT, _("Exit"))
        return menu

    def on_taskbar_activate(self, event):
        # Handle left-click, double-click, or Enter key on tray icon.
        # All these actions restore the app for accessibility (NVDA/JAWS).
        # Use CallLater to let the tray event fully complete before restoring.
        wx.CallLater(50, self.on_restore)

    def on_menu_select(self, event):
        eid = event.GetId()
        if eid == self.TBMENU_RESTORE:
            self.on_restore()
        elif eid == self.TBMENU_PLAYER_SHOW and self.on_player_show:
            self.on_player_show()
        elif eid == self.TBMENU_PLAYER_TOGGLE and self.on_player_toggle:
            self.on_player_toggle()
        elif eid == self.TBMENU_PLAYER_STOP and self.on_player_stop:
            self.on_player_stop()
        elif eid == self.TBMENU_CAST and self.on_cast:
            self.on_cast()
        elif eid == self.TBMENU_RECORD_STOP and self.on_record_stop:
            self.on_record_stop()
        elif eid == self.TBMENU_EXIT:
            self.on_exit()

class _ProgramMatchIndex(NamedTuple):
    """The per-playlist match features and the tables that answer a lookup.

    The strong match rules are equality rules, so they are dictionary
    lookups: a scan over every channel in the playlist cost half a second on
    a provider with 257,000 channels, on the GUI thread, for every row the
    user highlighted.
    """

    channels: List[Dict[str, str]]
    rows: List[tuple]
    by_tvg_id: Dict[str, Dict[str, str]]
    memo: Dict[tuple, Optional[Dict[str, str]]]
    by_name: Dict[str, tuple]
    by_tvg_name: Dict[str, tuple]
    by_canon: Dict[str, tuple]
    by_base: Dict[str, tuple]
    tvg_id_rows: List[tuple]
    mapping_version: int = 0
    id_collisions: Optional[Dict[str, list]] = None


def _channel_numbers(channel: Dict[str, str]) -> frozenset:
    """The channel numbers a playlist channel names.

    The id counts too, but a purely numeric one is a row number rather than a
    channel number.
    """
    return significant_channel_numbers(
        id_number_text(str(channel.get("tvg-id") or "")),
        str(channel.get("name") or ""),
        str(channel.get("tvg-name") or ""),
    )




class IPTVClient(AccessibleToolsMixin, ViewingToolsMixin, PersonalToolsMixin, PlanningMixin, LiveBufferMixin, EpgRoutingMixin, RecordingReportsMixin, UiMixin, M3uCacheMixin, wx.Frame):
    # Labels double as the stored ``media_player`` config value, so they stay
    # English here; N_() only marks the one non-brand entry for extraction and
    # the menu translates it at build time via _(label).
    PLAYER_KEYS = [
        (N_("Built-in Player"), "player_Internal"),
        ("VLC", "player_VLC"),
        ("MPC", "player_MPC"),
        ("MPC-BE", "player_MPCBE"),
        ("Kodi", "player_Kodi"),
        ("Winamp", "player_Winamp"),
        ("Foobar2000", "player_Foobar2000"),
        ("MPV", "player_MPV"),
        ("SMPlayer", "player_SMPlayer"),
        ("Totem", "player_Totem"),
        ("QuickTime", "player_QuickTime"),
        ("iTunes/Apple Music", "player_iTunes"),
        ("PotPlayer", "player_PotPlayer"),
        ("KMPlayer", "player_KMPlayer"),
        ("AIMP", "player_AIMP"),
        ("QMPlay2", "player_QMPlay2"),
        ("GOM Player", "player_GOMPlayer"),
        ("Audacious", "player_Audacious"),
        ("Fauxdacious", "player_Fauxdacious"),
        ("Clementine", "player_Clementine"),
        ("Strawberry", "player_Strawberry"),
        ("Amarok", "player_Amarok"),
        ("Rhythmbox", "player_Rhythmbox"),
        ("Pragha", "player_Pragha"),
        ("Lollypop", "player_Lollypop"),
        ("Exaile", "player_Exaile"),
        ("Quod Libet", "player_QuodLibet"),
        ("Gmusicbrowser", "player_Gmusicbrowser"),
        ("Xmms", "player_Xmms"),
        ("Vocal", "player_Vocal"),
        ("Haruna", "player_Haruna"),
        ("Celluloid", "player_Celluloid"),
    ]
    PLAYER_MENU_ATTRS = dict(PLAYER_KEYS)

    _SEARCH_LARGE_RESULT_THRESHOLD = 1500
    _SEARCH_PREVIEW_COUNT = 200
    _SEARCH_BATCH_SIZE = 800
    # Large channel views are installed in bounded UI batches. Parsing and
    # refresh work remain in their existing workers; these limits protect the
    # virtual list from one long model/count update.
    _PLAYLIST_LARGE_DISPLAY_THRESHOLD = 100_000
    _PLAYLIST_DISPLAY_BATCH_SIZE = 800
    _SEARCH_EPG_MIN_CHARS = 3
    _SEARCH_EPG_BROAD_CHANNEL_LIMIT = 75
    _SEARCH_EPG_RESULT_LIMIT = 100

    def __init__(self):
        super().__init__(None, title="Accessible IPTV Client", size=(800, 600))
        self.config = load_config()
        i18n.init_from_config(self.config)
        # Restore before any scheduler, reminders or playlist workers can run.
        try:
            if full_backup.apply_pending():
                self.config = load_config()
        except Exception as error:
            message_box(_("Could not finish restoring the backup. No background services were started.\n{error}").format(error=error),
                        _("Settings Backup"), wx.OK | wx.ICON_ERROR, parent=self)
            raise
        # Activate the user's language preference before any UI strings are built.
        i18n.init_from_config(self.config)
        channel_preferences.configure(self.config)
        self.playlist_sources = self.config.get("playlists", [])
        self.epg_sources = self.config.get("epgs", [])
        self.channels_by_group: Dict[str, List[Dict[str, str]]] = {}
        self.all_channels: List[Dict[str, str]] = []
        self.displayed: List[Dict[str, str]] = []
        self.current_group = "All Channels"
        # Favorite channels. The keys are provider-stable identities (see
        # favorites.channel_key); the set is what the list rows are painted from,
        # so it has to stay in step with the list.
        self.favorite_keys: List[str] = favorites.normalize(self.config.get("favorites"))
        self._favorite_key_set = set(self.favorite_keys)
        self._favorites_cache: Optional[List[Dict[str, str]]] = None
        self._playlist_index: Optional[PlaylistIndex] = None
        self._playlist_index_generation = 0
        self._playlist_index_building = False
        self.recent_channel_keys = favorites.normalize(self.config.get("recent_channels"))[:20]
        # Parallel list of real group keys, indexed like group_list, so group
        # names containing " (" round-trip correctly instead of being truncated.
        self._group_keys: List[str] = []
        # Playlist scope: which playlist the categories and channels come from.
        # Stored as the source's stable "id" (from the Playlist Manager); the
        # sentinel ALL_PLAYLISTS_SCOPE shows everything. Restored from config.
        self.playlist_scope = self.config.get("playlist_scope", ALL_PLAYLISTS_SCOPE)
        if not isinstance(self.playlist_scope, str):
            self.playlist_scope = ALL_PLAYLISTS_SCOPE
        # View mode: "live" (channels + catch-up, the default) or "vod"
        # (browsable movies & series). VOD is built lazily on first switch.
        self.view_mode = "live"
        self.vod_group_order: List[str] = []
        self.vod_groups: Dict[str, List[Dict]] = {}
        # Category keys in the order the Video on Demand tree lists them.
        self._vod_keys: List[str] = []
        self.vod_current_group: Optional[str] = None
        self.vod_loaded = False
        self.vod_loading = False
        self._vod_load_token = 0
        # When drilled into a series, the category to return to on "Back".
        self._vod_series_return_group: Optional[str] = None
        self.default_player = self.config.get("media_player", "Built-in Player")
        self.custom_player_path = self.config.get("custom_player_path", "")
        self.show_player_on_enter = self._bool_pref(self.config.get("show_player_on_enter", True), default=True)
        # Whether the read-only stream-URL field under the channel list exists at
        # all. It is useful (the Teleelevidenie script wants the URL) but it is
        # also the only thing Tab reaches from the channel list, so it is a
        # setting rather than a fixture.
        self.show_channel_url = self._bool_pref(self.config.get("show_channel_url", True), default=True)
        self.auto_check_updates = self._bool_pref(self.config.get("auto_check_updates", True), default=True)
        self.epg_importing = False
        # True while the import that is running was asked for by hand (File >
        # Import EPG to DB). A hand-started import owes the user a "finished"
        # box; the automatic background refresh must stay silent.
        self._epg_import_notify = False
        self.refresh_timer = None
        self.minimize_to_tray = bool(self.config.get("minimize_to_tray", False))
        self.tray_icon = None
        self._tray_allow_restore = False
        self._tray_ready_timer: Optional[wx.CallLater] = None
        self.provider_clients: Dict[str, object] = {}
        self.provider_epg_sources: List[str] = []
        self.provider_epg_by_source: Dict[str, List[str]] = {}
        # Guides named by plain M3U playlists' #EXTM3U headers (x-tvg-url),
        # kept apart so EPG Manager's checkbox can switch them off. Tracked per
        # playlist, so refreshing one playlist replaces only its own guides.
        self.playlist_epg_by_source: Dict[str, List[str]] = {}
        self.playlist_epg_sources: List[str] = []
        self._internal_player_frame: Optional[object] = None
        self._update_check_inflight = False
        self._update_install_pending = False
        # True from the moment the "Update available" prompt opens until the
        # download finishes, fails or is cancelled. A second update prompt on
        # top of the app-modal progress dialog left the main window disabled
        # with no dialog owning it - a dead app that only Task Manager could
        # close - so only one update flow is ever allowed to be on screen.
        self._update_prompt_open = False
        self._update_in_progress = False
        self._auto_update_check_scheduled = False
        self._update_check_timer: Optional[wx.Timer] = None
        self._playlist_load_token = 0
        self._pending_epg_autostart = False
        self._pending_epg_autostart_token = 0
        self._epg_autostart_timer: Optional[wx.CallLater] = None

        # Casting loads several network/media stacks and may start the local
        # stream proxy. Keep it lazy so the first window is not delayed.
        self.caster = None

        self.player_launcher = ExternalPlayerLauncher()

        # Subtitle speech (issue #37): one player-independent cue queue.
        # Screen-reader speech is the default; the app-owned TTS backend is
        # opt-in and Windows-only. Speech output is marshalled onto the UI
        # thread because cue sources (the MPV IPC reader) run off it.
        self._subtitle_manager = SubtitleSpeechManager(
            self._speak_subtitle_cue,
            ui_thread=wx.CallAfter,
            on_speak_error=self._on_subtitle_speak_error,
        )
        self._subtitle_manager.set_auto_speech(
            self._bool_pref(self.config.get("speak_subtitles", False)))
        # Session controller (issue #45, item 6): single owner for subtitle
        # sessions. Every playback transition activates one session and
        # cancels the previous; stale UI callbacks are dropped.
        self._subtitle_session = SubtitleSessionController(
            self._subtitle_manager, stop_speech=lambda: self._app_tts.stop())
        # wx is imported at module level. A local "import wx" here made wx a
        # local name for all of __init__ and crashed startup in v1.149.0.
        self._subtitle_session.set_ui_thread(wx.CallAfter)
        self._app_tts = AppTtsBackend()
        self._builtin_subtitle_token = None
        self._subtitle_output_preview = False
        self._app_tts_failure_announced = False
        if self._app_tts.available:
            self._app_tts.set_volume(self.config.get("subtitle_app_volume", 100))
            self._app_tts.set_rate(self.config.get("subtitle_app_rate", 0))
            saved_output = self.config.get("subtitle_app_output", "")
            if saved_output and not self._app_tts.set_output(saved_output):
                # Saved device is gone (unplugged Bluetooth/USB, ...): apply
                # the device-loss policy now rather than failing silently.
                self._apply_app_tts_device_policy()
            elif saved_output and self._app_tts.selected_output != saved_output:
                self.config["subtitle_app_output"] = self._app_tts.selected_output
                save_config(self.config)
        self._subtitle_output_timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self._check_subtitle_output, self._subtitle_output_timer)
        if self._app_tts.available:
            self._subtitle_output_timer.Start(500)

        # Recording Manager
        self.recorder = recorder.RecordingManager()
        import recording_limits
        self.recorder.connection_policy = lambda url, metadata, active: recording_limits.check_start(
            self.config, url, metadata, active)
        self.recorder.storage_min_mib = recording_storage.normalize_reserve(self.config.get("recording_min_free_mib"))
        self.recorder.storage_preferences = storage_monitor.settings(self.config)
        self.recorder.on_storage_warning = self._recording_space_warning
        self._suppress_recording_notifications = False
        # Media-type detection (issue #33): per-session probe cache plus the
        # ownership of classification probes and their FFmpeg processes.
        self._media_type_cache = media_type.MediaTypeCache()
        self._media_probe_lock = threading.Lock()
        self._media_probe_inflight = {}
        self._media_probe_procs = {}
        self._media_probe_token = 0
        self._dvr_dialog = None
        self.dvr_scheduler = None
        # A menu Exit, Ctrl+Q or a tray-menu Exit is a real application exit,
        # unlike clicking the window close button when "minimize to tray" is
        # enabled.  Keep this separate from _exit_forced: the latter deliberately
        # bypasses the recording-loss confirmation for a system shutdown/update.
        self._exit_requested = False

        # Shut down the computer once recording is finished (Recordings menu).
        # ``_recorded_since_shutdown_armed`` is what stops the option powering the
        # machine off the moment it is switched on: there has to be something to
        # wait for first.
        # Arming is an explicit action for this run. A saved value from an
        # earlier run must not trigger shutdown after a failed cancellation.
        self._shutdown_after_recordings = False
        self.config["shutdown_after_recordings"] = False
        self._recorded_since_shutdown_armed = False
        self._shutdown_dialog = None
        # Set when we are exiting on purpose (an update, or our own shutdown), so
        # on_close does not bounce the window into the tray instead of closing.
        self._exit_forced = False
        # Flush notifications that had to wait behind a modal box as soon as the
        # last box closes, whoever opened it.
        self._modal_box_depth = 0
        set_modal_box_closed_hook(self._drain_deferred_notifications)
        # What the built-in player is currently showing, so its Record button
        # knows which channel to record.
        self._internal_player_channel: Optional[Dict[str, str]] = None
        self._internal_player_stream_kind = "live"
        self._active_cast_source_url = ""
        # ...and which channel the audio track picked in the player belongs to.
        self._internal_player_audio_key = ""
        # Live catch-up download progress dialogs, by recorder id.
        self._catchup_downloads: Dict[int, "CatchupDownloadDialog"] = {}
        self._catchup_dialog_open = False
        # Auto-retry bookkeeping for failed catch-up downloads, keyed by the
        # *original* recorder id so the attempt budget survives retries (each
        # retry gets a fresh recorder id).
        self._catchup_retry_state: Dict[int, int] = {}
        self._catchup_retry_timers: Dict[int, threading.Timer] = {}

        # batch-population state to avoid UI hangs
        self._populate_token = 0
        self._search_token = 0
        # App-level responsiveness gate (#106): source of the search
        # lane's generations; the playlist lane adopted it in #107, the
        # EPG/now-playing lanes adopt it in #109.
        self._work_gate = responsiveness.WorkGate()
        self._channel_search_lock = threading.Lock()

        # Bulk on-air programme labels for the channel rows, keyed by
        # canonicalized EPG channel name; values are " — Title (HH:MM–HH:MM)"
        # suffixes appended to the row text so arrowing through the list
        # announces what is on, no Tab to a separate field required.
        self._now_playing_labels: Dict[str, str] = {}
        self._now_playing_lock = threading.Lock()
        self._now_playing_timer: Optional[wx.Timer] = None
        self._now_playing_refreshed_at = 0.0
        # On-air episode description per canonical channel name, refreshed
        # with the row labels; the episode description field reads from it.
        self._now_playing_descriptions: Dict[str, str] = {}
        
        # Caching map: canonical_name -> db_channel_id
        self._epg_match_cache: Dict[str, Optional[str]] = {}
        self._epg_match_lock = threading.Lock()
        self._program_match_generation = 0
        # Dedicated executor for EPG lookups to avoid thread-spawning overhead
        self._epg_executor = concurrent.futures.ThreadPoolExecutor(max_workers=2, thread_name_prefix="EPGFetch")
        self._db_tune_lock = threading.Lock()
        self._db_tune_started = False
        self._build_ui()
        self._info_status_bar = self.CreateStatusBar()
        install_help_hooks(wx.GetApp())
        self._start_now_playing_timer()
        threading.Thread(target=self._refresh_now_playing_labels, daemon=True).start()
        self.Centre()

        self.group_list.Append(_("Loading playlists..."))
        # The playlist is still loading: a search that rebuilds the categories
        # must not replace that with "No channels found.".
        self._playlist_loading = True
        self.Show()

        # Defer non-UI startup work until the frame has had a chance to paint.
        wx.CallLater(50, self._run_deferred_startup_tasks)

        self.Bind(wx.EVT_ICONIZE, self.on_minimize)
        self.Bind(wx.EVT_CLOSE, self.on_close)

    def _run_deferred_startup_tasks(self):
        self._report_finished_update()
        # A successful update leaves its ~95 MB staging dir in %TEMP% (the
        # helper runs from inside it); clear old ones off the UI thread.
        threading.Thread(
            target=updater.sweep_stale_update_dirs, daemon=True, name="UpdateTempSweep"
        ).start()
        self._ensure_db_tuned_background()
        self._start_dvr_scheduler()
        start_power = getattr(self, "_start_recording_power", None)
        if callable(start_power):
            start_power()
        start_reminders = getattr(self, '_start_reminders', None)
        if callable(start_reminders):
            start_reminders()
        self.start_playlist_load()
        start_searches = getattr(self, '_start_saved_searches', None)
        if callable(start_searches):
            start_searches()

    def _ensure_db_tuned_background(self):
        with self._db_tune_lock:
            if self._db_tune_started:
                return
            self._db_tune_started = True

        def tune_db():
            try:
                self._ensure_db_tuned()
            except Exception:
                LOG.exception("Failed to tune EPG database during startup.")

        threading.Thread(target=tune_db, daemon=True, name="EPGDBTune").start()

    def _ensure_dvr_scheduler(self, *, start: bool = False):
        scheduler = getattr(self, "dvr_scheduler", None)
        if scheduler is None:
            scheduler = dvr.DVRScheduler(
                get_dvr_schedule_path(),
                on_start=self._start_scheduled_recording,
                on_stop=self._stop_scheduled_recording,
                on_update=self._on_dvr_schedule_updated,
                on_series=self._refresh_series_recordings,
                on_save_error=lambda: wx.CallAfter(
                    self._show_or_queue_message_box,
                    _("The recording schedule could not be saved. Check available disk space and write permissions."),
                    _("Scheduled Recordings"), wx.OK | wx.ICON_WARNING),
                poll_seconds=10,
            )
            self.dvr_scheduler = scheduler
            if getattr(scheduler, "load_warning", ""):
                wx.CallAfter(self._show_or_queue_message_box, scheduler.load_warning,
                             _("Scheduled Recordings"), wx.OK | wx.ICON_WARNING)
        if start:
            scheduler.start()
        return scheduler

    def _start_dvr_scheduler(self):
        try:
            self._ensure_dvr_scheduler(start=True)
        except Exception:
            LOG.exception("Failed to start DVR scheduler.")

    def _stop_dvr_scheduler(self, *, wait: bool = False):
        scheduler = getattr(self, "dvr_scheduler", None)
        if scheduler is not None:
            scheduler.stop(wait=wait)

    def _ensure_caster(self):
        caster = getattr(self, "caster", None)
        if caster is None:
            from casting import CastingManager

            caster = CastingManager()
            caster.start()
            self.caster = caster
        return caster

    def _schedule_auto_update_check(self):
        """Check for updates once at startup, then once every hour."""
        if getattr(self, "_auto_update_check_scheduled", False):
            return
        if not self.auto_check_updates:
            return
        self._auto_update_check_scheduled = True
        # Startup check, a few seconds in so playlist loading is not disturbed.
        wx.CallLater(
            _AUTO_UPDATE_DELAY_AFTER_PLAYLIST_MS,
            lambda: self._start_update_check(interactive=False),
        )
        # And then steady hourly checks for the rest of the session.
        self._start_update_check_timer()

    def _start_update_check_timer(self):
        try:
            if getattr(self, "_update_check_timer", None):
                return
            self._update_check_timer = wx.Timer(self)
            self.Bind(wx.EVT_TIMER, self._on_update_check_timer, self._update_check_timer)
            self._update_check_timer.Start(_AUTO_UPDATE_CHECK_INTERVAL_MS, wx.TIMER_CONTINUOUS)
        except Exception:
            self._update_check_timer = None

    def _stop_update_check_timer(self):
        try:
            if getattr(self, "_update_check_timer", None):
                self._update_check_timer.Stop()
                try:
                    self.Unbind(wx.EVT_TIMER, handler=self._on_update_check_timer,
                                source=self._update_check_timer)
                except Exception:
                    LOG.debug("IPTVClient._stop_update_check_timer: ignored exception", exc_info=True)
                self._update_check_timer = None
        except Exception:
            self._update_check_timer = None

    def _on_update_check_timer(self, _event):
        if self.auto_check_updates:
            self._start_update_check(interactive=False)

    def _record_auto_update_check_attempt(self):
        try:
            self.config["update_last_auto_check_epoch"] = int(time.time())
            save_config(self.config)
        except Exception:
            LOG.debug("IPTVClient._record_auto_update_check_attempt: ignored exception", exc_info=True)

    # ------------------------------------------------------------------ #
    # Favorites                                                          #
    # ------------------------------------------------------------------ #
    def _favorites_group_label(self, count: int) -> str:
        return _("Favorites") + " ({count})".format(count=count)

    def _favorite_channels(self) -> List[Dict[str, str]]:
        """The favorited channels in playlist order, rebuilt only when it changed.

        Scanning 300k channels is cheap but not free, and this is asked for on
        every category refresh, so the result is cached until the favorites or the
        playlist change.
        """
        if self._favorites_cache is None:
            self._favorites_cache = favorites.filter_channels(
                self.scoped_all_channels(include_hidden=True), self._favorite_key_set)
        return self._favorites_cache

    def _invalidate_favorites_cache(self):
        self._favorites_cache = None
        self._favorite_key_set = set(favorites.resolve_legacy_keys(self.favorite_keys, self.all_channels))

    def _invalidate_program_match_index(self):
        """Drop EPG channel-match work that belongs to the old playlist."""
        self._program_match_generation = getattr(self, "_program_match_generation", 0) + 1
        self._program_match_cache = None

    def _invalidate_playlist_index(self):
        self._playlist_index = None
        self._playlist_index_generation = getattr(self, "_playlist_index_generation", 0) + 1

    def _get_playlist_index(self) -> Optional[PlaylistIndex]:
        """Return a ready navigation index without blocking the UI thread."""
        index = getattr(self, "_playlist_index", None)
        if (index is not None
                and index.channels is self.all_channels
                and getattr(self, "_playlist_index_generation", 0)
                == getattr(self, "_playlist_load_token", 0)):
            return index
        return None

    def _warm_playlist_index_background(self):
        """Build the optional navigation index after publication, off the UI thread."""
        channels = self.all_channels
        groups = self.channels_by_group
        generation = getattr(self, "_playlist_load_token", 0)
        if (getattr(self, "_playlist_index_building", False)
                or (self._playlist_index is not None
                    and self._playlist_index.channels is channels
                    and getattr(self, "_playlist_index_generation", 0) == generation)):
            return
        self._playlist_index_building = True
        self._playlist_index_building_generation = generation

        def worker():
            _lower_current_thread_priority()
            try:
                index = PlaylistIndex(channels, groups)
                index.set_all_groups(groups)
            except Exception:
                LOG.warning("IPTVClient: playlist index unavailable; using scan path", exc_info=True)
                try:
                    wx.CallAfter(self._finish_playlist_index_warm, None, channels, generation)
                except Exception:
                    LOG.debug("IPTVClient: could not report index failure", exc_info=True)
                return
            try:
                wx.CallAfter(self._finish_playlist_index_warm, index, channels, generation)
            except Exception:
                LOG.debug("IPTVClient: could not publish playlist index", exc_info=True)

        threading.Thread(target=worker, name="playlist-index", daemon=True).start()

    def _finish_playlist_index_warm(self, index, channels, generation):
        if (self.all_channels is not channels
                or getattr(self, "_playlist_load_token", 0) != generation):
            if (getattr(self, "_playlist_index_building_generation", None)
                    == generation):
                self._playlist_index_building = False
            return
        self._playlist_index_building = False
        if index is not None:
            self._playlist_index = index
            self._playlist_index_generation = generation

    def _is_favorite(self, channel: Optional[Dict[str, str]]) -> bool:
        key = favorites.channel_key(channel)
        return bool(key) and key in self._favorite_key_set

    def _source_for_group(self, group) -> List[Dict[str, str]]:
        """The channels a category holds. "All Channels" and "Favorites" are sentinels."""
        if group == favorites.FAVORITES_GROUP:
            return self._favorite_channels()
        if group == "All Channels":
            return self.scoped_all_channels()
        if (isinstance(group, tuple) and len(group) == 3
                and group[0] == "playlist-group"):
            _marker, scope, category = group
            return [
                channel for channel in self.scoped_channels_by_group().get(category, [])
                if str(channel.get("playlist-id") or "") == scope
            ]
        if (isinstance(group, tuple) and len(group) == 2
                and group[0] == "playlist-all"):
            _marker, scope = group
            return [
                channel for channel in self.scoped_all_channels()
                if str(channel.get("playlist-id") or "") == scope
            ]
        if isinstance(group, tuple) and len(group) == 2 and group[0] == "category":
            group = group[1]
        return self.scoped_channels_by_group().get(group, [])

    # ------------------------------------------------------------------ #
    # Playlist scope (categories and channels from a single playlist)
    # ------------------------------------------------------------------ #
    def _scoped_sources(self) -> List[dict]:
        """The playlist sources visible in the scope picker, in playlist-manager order."""
        return _tagged_sources(self.playlist_sources)

    def _scope_choice_label(self, src: dict) -> str:
        """The combo label for a playlist: what the Playlist Manager shows."""
        if isinstance(src, str):
            name = normalize_source_names(self.config.get("playlist_names")).get(source_name_key(src))
            if name:
                return name
            if src.startswith(("http://", "https://")):
                parsed = urllib.parse.urlsplit(src)
                return parsed.hostname or _("Playlist")
            return os.path.basename(src)
        stype = (src.get("type") or "").lower()
        name = src.get("name") or src.get("username") or src.get("base_url") or _("Provider")
        if stype == "xtream":
            return _("Xtream Codes – {name}").format(name=name)
        if stype == "stalker":
            return _("Stalker Portal – {name}").format(name=name)
        return _("Provider – {name}").format(name=name)

    def _fill_playlist_scope_combo(self):
        """(Re)build the scope combo entries and select the stored scope.

        Safe to call before ``__init__`` state exists: ``_build_ui`` runs it
        while the frame is still being assembled.
        """
        combo = getattr(self, "playlist_scope_combo", None)
        if combo is None:
            return
        combo.Clear()
        combo.Append(_("All playlists"))
        for src in self._scoped_sources():
            combo.Append(self._scope_choice_label(src))
        combo.SetSelection(self._combo_index_for_scope(self.playlist_scope))

    def _combo_index_for_scope(self, scope: str) -> int:
        """Combo index for a stored scope; an unknown id falls back to All."""
        if scope != ALL_PLAYLISTS_SCOPE:
            for i, src in enumerate(_tagged_sources(self.playlist_sources), start=1):
                if _source_scope_id(src) == scope:
                    return i
        return 0

    def on_playlist_scope_changed(self, _event, scope=None):
        """Switch the category and channel lists to the selected playlist."""
        if scope is None:
            scope = _scope_for_combo_selection(self.playlist_sources, self.playlist_scope_combo.GetSelection())
        if scope == self.playlist_scope:
            return
        self.playlist_scope = scope
        self.config["playlist_scope"] = scope
        save_config(self.config)
        self._invalidate_favorites_cache()
        # Reset the category to the top so the view cannot point at a category
        # that no longer exists in this playlist.
        self.current_group = "All Channels"
        try:
            self.filter_box.ChangeValue("")
        except Exception:
            LOG.debug("IPTVClient.on_playlist_scope_changed: ignored exception", exc_info=True)
        IPTVClient._invalidate_vod_catalog(self)
        if getattr(self, "view_mode", "live") == "vod":
            self._load_vod_catalog(preserve_focus=True)
        else:
            self._refresh_group_ui(preserve_focus=True)
        if _event is None and hasattr(self.playlist_scope_combo, "SetFocus"):
            self.playlist_scope_combo.SetFocus()

    def on_playlist_scope_mouse_down(self, event):
        self._scope_mouse_armed = True
        event.Skip()

    def on_playlist_scope_choice(self, event):
        """Arrow choices are previews; a mouse choice is an activation."""
        if getattr(self, "_scope_mouse_armed", False):
            scope = _scope_for_combo_selection(self.playlist_sources, self.playlist_scope_combo.GetSelection())
            wx.CallAfter(self._commit_playlist_scope_mouse_choice, scope)

    def _commit_playlist_scope_mouse_choice(self, scope):
        # A keyboard choice can precede its key hook; let that hook cancel the
        # mouse arm before deciding whether this was an activation.
        if getattr(self, "_scope_mouse_armed", False):
            self._scope_mouse_armed = False
            self.on_playlist_scope_changed(True, scope)

    def scoped_all_channels(self, *, include_hidden: bool = False) -> List[Dict[str, str]]:
        """``self.all_channels`` filtered to the playlist scope, without hidden categories."""
        get_index = getattr(self, "_get_playlist_index", None)
        index = get_index() if get_index is not None else None
        if index is not None:
            channels = index.all_for_scope(self.playlist_scope)
        else:
            channels = _scoped_channels(self.all_channels, self.playlist_scope)
        hidden = IPTVClient._hidden_categories(self)
        if include_hidden or not hidden:
            return channels
        cached = getattr(self, "_visible_channels_cache", None)
        if cached is None or cached[0] is not channels or cached[1] != hidden:
            cached = self._visible_channels_cache = (
                channels, hidden, viewing_tools.visible_channels(channels, hidden))
        return cached[2]

    def scoped_channels_by_group(self) -> Dict[str, List[Dict[str, str]]]:
        """``self.channels_by_group`` filtered like :meth:`scoped_all_channels`."""
        get_index = getattr(self, "_get_playlist_index", None)
        index = get_index() if get_index is not None else None
        hidden = IPTVClient._hidden_categories(self)
        if index is not None:
            return viewing_tools.visible_groups(index.groups_for_scope(self.playlist_scope), hidden)
        scope = self.playlist_scope
        if scope == ALL_PLAYLISTS_SCOPE:
            return viewing_tools.visible_groups(self.channels_by_group, hidden)
        return viewing_tools.visible_groups({
            grp: [ch for ch in lst if _scope_includes_channel(ch, scope)]
            for grp, lst in self.channels_by_group.items()
            if any(_scope_includes_channel(ch, scope) for ch in lst)
        }, hidden)

    def _sync_favorites_from_config(self):
        """Re-read favorites after the config has been reloaded from disk."""
        keys = favorites.normalize(self.config.get("favorites"))
        if keys == self.favorite_keys:
            return
        self.favorite_keys = keys
        self._favorite_key_set = set(keys)
        self._invalidate_favorites_cache()

    def _decorate_channel_label(self, name: str, channel: Dict[str, str]) -> str:
        """Row text for a channel, marking favorites and the on-air programme.

        A screen reader reads the row text, so the favorite marker is a word
        rather than a star glyph: NVDA says nothing at all for most symbols at
        the default punctuation level. Inside the Favorites category every row
        would carry it, which is pure noise, so it is left off there. The
        current episode is appended at the end — like Televizo or IPTV Extreme
        Pro do — so arrowing through the list announces what is playing
        without a trip to a separate EPG field.
        """
        label = name
        favorite_set = getattr(self, "_favorite_key_set", None)
        shown = (getattr(self, "vod_current_group", None) if getattr(self, "view_mode", "live") == "vod"
                 else self.current_group)
        if favorite_set and shown != favorites.FAVORITES_GROUP:
            try:
                if favorites.channel_key(channel) in favorite_set:
                    label = _("{name} (Favorite)").format(name=name)
            except Exception:
                LOG.debug("IPTVClient._decorate_channel_label: ignored exception", exc_info=True)
        return label + self._now_playing_suffix(channel)

    def _now_playing_suffix(self, channel: Dict[str, str]) -> str:
        """" — Title (HH:MM–HH:MM)" for the on-air programme, from the bulk cache."""
        # getattr guards: non-GUI test doubles stand in for the frame.
        if getattr(self, "view_mode", "live") != "live":
            return ""
        if not getattr(self, "config", {}).get("epg_enabled", True):
            return ""
        with getattr(self, "_now_playing_lock", threading.Lock()):
            cache = getattr(self, "_now_playing_labels", {})
            if not cache:
                return ""
            return cache.get(_now_playing_key(channel), "")

    def _refresh_now_playing_labels(self, force: bool = False):
        """One bulk query: the on-air programme of every EPG channel, for row labels."""
        if not getattr(self, "config", {}).get("epg_enabled", True):
            return
        now = time.time()
        if not force and now - getattr(self, "_now_playing_refreshed_at", 0.0) < 30:
            return
        # The refresh works in the gate's now_playing lane (#109): it
        # defers while the user is interacting, and a newer refresh
        # supersedes this one at the checkpoints below so stale labels
        # never publish. Deferral happens before the throttle timestamp
        # moves, so the retry is not swallowed by the 30 s guard.
        gate = getattr(self, "_work_gate", None)
        if gate is None:
            gate = self._work_gate = responsiveness.WorkGate()
        if gate.interaction_active():
            self._retry_now_playing_later(force)
            return
        ticket = gate.begin("now_playing")
        self._now_playing_refreshed_at = now
        playlist_channels = getattr(self, "all_channels", None)
        if playlist_channels is None:
            playlist_channels = []
        playlist_generation = getattr(self, "_playlist_load_token", 0)
        try:
            db = EPGDatabase(get_db_path(), readonly=True)
            try:
                channels = db.get_all_now_next()
                known_ids = db.get_channel_ids_lower()
            finally:
                db.close()
        except Exception:
            LOG.debug("IPTVClient._refresh_now_playing_labels: ignored exception", exc_info=True)
            return
        if not ticket.checkpoint():
            LOG.debug("IPTVClient._refresh_now_playing_labels: dropped superseded refresh")
            return
        # Labels and descriptions walk the same guide indexes; build
        # them once here instead of once per builder (Farhan Khan, #113).
        # The indexes kwarg is only passed for mapping-shaped results,
        # which keeps test doubles with the old builder signature working.
        indexes = guide_indexes(channels) if hasattr(channels, "items") else None
        label_kwargs = {"known_ids": known_ids, "playlist_channels": playlist_channels}
        description_kwargs = dict(label_kwargs)
        if indexes is not None:
            label_kwargs["indexes"] = indexes
            description_kwargs["indexes"] = indexes
        mapping = self._build_now_playing_labels(channels, **label_kwargs)
        descriptions = self._build_now_playing_descriptions(channels, **description_kwargs)
        if not ticket.checkpoint():
            LOG.debug("IPTVClient._refresh_now_playing_labels: dropped superseded result")
            return
        if (getattr(self, "all_channels", None) is not playlist_channels
                or getattr(self, "_playlist_load_token", 0) != playlist_generation):
            LOG.debug("IPTVClient._refresh_now_playing_labels: dropped stale result")
            return
        with self._now_playing_lock:
            changed = mapping != self._now_playing_labels
            self._now_playing_labels = mapping
            desc_changed = descriptions != self._now_playing_descriptions
            self._now_playing_descriptions = descriptions
        if changed:
            wx.CallAfter(self._refresh_channel_row_texts)
        elif desc_changed:
            # Only the description cache moved; refresh the field for the
            # row the user is sitting on.
            wx.CallAfter(self.on_highlight)

    def _retry_now_playing_later(self, force: bool) -> None:
        """Re-run a deferred now-playing refresh once interaction settles."""
        def _again():
            threading.Thread(
                target=self._refresh_now_playing_labels,
                kwargs={"force": force},
                daemon=True,
            ).start()

        wx.CallLater(1000, _again)

    def _build_now_playing_labels(self, channels: Dict[str, Dict[str, object]],
                                  known_ids=None, playlist_channels=None,
                                  indexes=None) -> Dict[str, str]:
        """Match every playlist channel to its EPG channel, fuzzily.

        Exact normalized names miss a lot of channels ("TVP 1 HD" against a
        "TVP 1" guide entry, renamed feeds, ...), so the lookup walks the same
        signals the EPG view uses: tvg-id first (expanded variants included),
        then normalized names with noise words stripped. The returned map is
        keyed by ``_now_playing_key``: the normalized name plus the tvg-id, so
        same-named channels with different guides (a provider's several
        "CBC News" feeds) each keep their own programme.
        """
        if indexes is None:
            indexes = guide_indexes(channels)

        mapping: Dict[str, str] = {}
        if playlist_channels is None:
            playlist_channels = getattr(self, "all_channels", None) or []
        for channel in playlist_channels:
            name_key = _now_playing_key(channel)
            if not name_key or name_key in mapping:
                continue
            entry = match_guide_channel(channel, indexes, known_ids)
            if not entry:
                continue
            suffix = ""
            now_show = entry.get("now")
            if now_show:
                text = self._programme_label(now_show, with_end=True)
                if text:
                    suffix = " — " + text
            next_show = entry.get("next")
            if next_show:
                text = self._programme_label(next_show, with_end=False)
                if text:
                    suffix += " — " + _("Next: {programme}").format(programme=text)
            if suffix:
                mapping[name_key] = suffix
        return mapping

    def _build_now_playing_descriptions(
            self, channels: Dict[str, Dict[str, object]], known_ids=None,
            playlist_channels=None, indexes=None) -> Dict[str, str]:
        """On-air episode description per playlist channel (``_now_playing_key``).

        Same fuzzy channel match as the row labels, but carries the long
        description text for the Tab-reachable description field instead of
        the short row suffix. Channels with no match or no on-air
        description are simply absent; the field shows a placeholder.
        """
        if indexes is None:
            indexes = guide_indexes(channels)
        mapping: Dict[str, str] = {}
        if playlist_channels is None:
            playlist_channels = getattr(self, "all_channels", None) or []
        for channel in playlist_channels:
            name_key = _now_playing_key(channel)
            if not name_key or name_key in mapping:
                continue
            entry = match_guide_channel(channel, indexes, known_ids)
            if not entry:
                continue
            now_show = entry.get("now")
            if not now_show:
                continue
            text = (now_show.get("description") or "").strip()
            if text:
                mapping[name_key] = text
        return mapping

    def _programme_label(self, show: Dict[str, str], *, with_end: bool) -> str:
        """"Title (HH:MM–HH:MM)" (or "Title (HH:MM)"), for the row suffixes."""
        title = (show.get("title") or "").strip()
        if not title:
            return ""
        try:
            start = _local_hhmm(show["start"])
            if not with_end:
                return "{title} ({start})".format(title=title, start=start)
            return "{title} ({start}–{end})".format(
                title=title, start=start, end=_local_hhmm(show["end"]))
        except Exception:
            LOG.debug("IPTVClient._programme_label: ignored exception", exc_info=True)
            return title

    def _refresh_channel_row_texts(self):
        """Re-render the virtual rows so the next focus reads the new labels."""
        try:
            count = self.channel_list.GetItemCount()
            if count:
                self.channel_list.RefreshItems(0, count - 1)
        except Exception:
            LOG.debug("IPTVClient._refresh_channel_row_texts: ignored exception", exc_info=True)

    def _start_now_playing_timer(self):
        try:
            if self._now_playing_timer or not self.config.get("epg_enabled", True):
                return
            self._now_playing_timer = wx.Timer(self)
            self.Bind(wx.EVT_TIMER, self._on_now_playing_timer, self._now_playing_timer)
            self._now_playing_timer.Start(60000, wx.TIMER_CONTINUOUS)
        except Exception:
            self._now_playing_timer = None

    def _stop_now_playing_timer(self):
        try:
            if self._now_playing_timer:
                self._now_playing_timer.Stop()
                try:
                    self.Unbind(wx.EVT_TIMER, handler=self._on_now_playing_timer,
                                source=self._now_playing_timer)
                except Exception:
                    LOG.debug("IPTVClient._stop_now_playing_timer: ignored exception", exc_info=True)
                self._now_playing_timer = None
        except Exception:
            self._now_playing_timer = None

    def _on_now_playing_timer(self, _event):
        self._refresh_epg_when_due()
        # Nobody reads the row labels while the window sits in the tray, and
        # each refresh is a guide query plus a match of every channel.
        # restore_from_tray refreshes them as the window comes back.
        if not self.IsShown():
            return
        threading.Thread(target=self._refresh_now_playing_labels, daemon=True).start()

    def _toggle_favorite_selected(self, *_args):
        channel = self._favorite_target()
        if not channel:
            message_box(_("Select a channel first."), _("Favorites"),
                          wx.OK | wx.ICON_INFORMATION)
            return
        self._toggle_favorite(channel)

    def _toggle_favorite(self, channel: Dict[str, str]):
        """Add or remove a channel, then tell the user which it was."""
        if not favorites.channel_key(channel):
            message_box(_("This entry cannot be added to Favorites."), _("Favorites"),
                          wx.OK | wx.ICON_WARNING)
            return
        was_favorite = self._is_favorite(channel)
        if not was_favorite and channel.get("resume-type") == "episode":
            message_box(_("Add the whole series to Favorites instead: go back to the list "
                          "of series and press Ctrl+D there."), _("Favorites"),
                        wx.OK | wx.ICON_INFORMATION)
            return
        keys, is_favorite = favorites.toggle(self.favorite_keys, channel, channels=self.all_channels)
        self.favorite_keys = keys
        self._favorite_key_set = set(keys)
        self.config["favorites"] = keys
        save_config(self.config)
        self._invalidate_favorites_cache()
        self._update_favorites_group_row()
        self._sync_favorite_menu_item()
        name = self._channel_display_name(channel)
        if getattr(self, "view_mode", "live") == "vod":
            self._vod_favorite_changed()
            return
        if was_favorite and self.current_group == favorites.FAVORITES_GROUP:
            # The row this was on has just left the category being displayed.
            self._rebuild_favorites_view(name)
            return
        self._announce_channel_row()
        LOG.debug("Favorite %s: %s", "added" if is_favorite else "removed", name)

    def _announce_channel_row(self):
        """Re-fire focus on the current row so the screen reader re-reads it.

        Changing a virtual row's text does not make NVDA say anything, and the
        favorite marker is part of that text, so the focus event is the feedback
        that the channel was added or removed.
        """
        announce = getattr(self.channel_list, "announce_item", None)
        if not callable(announce):
            return
        try:
            announce(self.channel_list.GetSelection())
        except Exception:
            LOG.debug("IPTVClient._announce_channel_row: ignored exception", exc_info=True)

    def _announce_what_is_playing(self, _event=None) -> None:
        channel = getattr(self, "_internal_player_channel", None)
        if not channel:
            recent = self._recent_channels()
            channel = recent[0] if recent else self._selected_channel()
        if not channel:
            self._show_playing_info(_("No channel is selected."))
            return

        def fetch():
            name = self._channel_display_name(channel)
            now = datetime.datetime.now(datetime.timezone.utc)
            current = upcoming = None
            try:
                db = EPGDatabase(get_db_path(), readonly=True)
                try:
                    programmes = db.get_schedule(
                        channel, now - datetime.timedelta(hours=12),
                        now + datetime.timedelta(hours=6))
                finally:
                    db.close()
                for program in programmes:
                    start = dvr.parse_epg_utc(program["start"])
                    end = dvr.parse_epg_utc(program["end"])
                    if start <= now < end:
                        current = program
                    elif start > now and upcoming is None:
                        upcoming = program
            except Exception:
                LOG.debug("Could not load current programme", exc_info=True)

            def describe(program):
                if not program:
                    return _("Guide information unavailable")
                start = utc_to_local(dvr.parse_epg_utc(program["start"]))
                end = utc_to_local(dvr.parse_epg_utc(program["end"]))
                return _("{title}, {start} to {end}").format(
                    title=dvr.program_title(program),
                    start=start.strftime("%H:%M"), end=end.strftime("%H:%M"))

            recording = bool(self.recorder.is_recording(self._channel_record_key(channel)))
            text = _("{channel}. Now: {current}. Next: {next}. Recording: {recording}.").format(
                channel=name, current=describe(current), next=describe(upcoming),
                recording=_("Yes") if recording else _("No"))
            wx.CallAfter(self._show_playing_info, text)

        self._epg_executor.submit(fetch)

    def _show_playing_info(self, text: str) -> None:
        frame = getattr(self, "_internal_player_frame", None)
        if frame is not None and frame.IsShown():
            frame.status_label.SetLabel(text)
            frame._speak(frame.status_label)
            return
        status_bar = getattr(self, "_info_status_bar", None)
        if status_bar is not None:
            status_bar.SetStatusText(text)
        self._speak(text)

    def _speak(self, text: str, category: str = "guide") -> None:
        # Per-event switches: a category turned off in the Automatic
        # Announcements menu stays silent; the level still applies to
        # the player window's own status speech.
        if not announce_event_enabled(self.config, category):
            return
        live_announce.speak(text)

    def _speak_subtitles(self, text: str) -> None:
        self._speak(text, "subtitles")

    def _rebuild_favorites_view(self, removed_name: str = ""):
        """Refresh the Favorites category after a channel was removed from it."""
        index = self.channel_list.GetSelection()
        entries = [{"type": "channel", "data": ch} for ch in IPTVClient._in_chosen_order(self, self._favorite_channels())]
        self._populate_token += 1
        IPTVClient._replace_displayed(self, entries)
        if not entries:
            self.url_display.SetValue("")
            # Nothing left to focus here, so hand the user back to the categories.
            self._refresh_group_ui()
            message_box(_("{name} was removed. Favorites is now empty.").format(name=removed_name),
                          _("Favorites"), wx.OK | wx.ICON_INFORMATION)
            return
        self.channel_list.SetSelection(min(max(index, 0), len(entries) - 1))
        self.on_highlight()
        self._announce_channel_row()

    def _update_favorites_group_row(self):
        """Insert, relabel or drop the Favorites category without moving focus.

        A full ``_refresh_group_ui`` would repopulate the channel list and pull
        focus out of it, which is exactly what must not happen while the user is
        marking favorites from the channel list.
        """
        vod_view = getattr(self, "view_mode", "live") != "live"
        keys = getattr(self, "_vod_keys", []) if vod_view else self._group_keys
        if vod_view:
            if not keys or self._vod_series_return_group:
                return  # still loading, or inside a series
        elif not keys or keys[0] != "All Channels":
            return  # still loading, or showing the placeholder row
        count = len(self._vod_items(favorites.FAVORITES_GROUP) if vod_view else self._favorite_channels())
        first = 0 if vod_view and keys[0] != viewing_tools.ALL_VOD else 1
        try:
            existing = keys.index(favorites.FAVORITES_GROUP)
        except ValueError:
            existing = -1
        selection = self.group_list.GetSelection()
        try:
            if count and existing == -1:
                self.group_list.Insert(self._favorites_group_label(count), first)
                keys.insert(first, favorites.FAVORITES_GROUP)
                if selection != wx.NOT_FOUND and selection >= first:
                    selection += 1
            elif count and existing != -1:
                self.group_list.SetString(existing, self._favorites_group_label(count))
            elif not count and existing != -1:
                self.group_list.Delete(existing)
                keys.pop(existing)
                if selection != wx.NOT_FOUND and selection > existing:
                    selection -= 1
                elif selection == existing:
                    selection = 0
                    if vod_view:
                        self.vod_current_group = None
                    else:
                        self.current_group = "All Channels"
            if selection != wx.NOT_FOUND and 0 <= selection < self.group_list.GetCount():
                self.group_list.SetSelection(selection)
        except Exception:
            LOG.debug("IPTVClient._update_favorites_group_row: ignored exception", exc_info=True)

    def _favorite_action_label(self, channel: Optional[Dict[str, str]] = None) -> str:
        """Whether the favorites action would add or remove, for the channel it will hit."""
        if channel is None:
            channel = self._favorite_target()
        return _("Remove from Favorites") if self._is_favorite(channel) else _("Add to Favorites")

    def _go_to_favorites(self, *_args):
        """Move the category selection to Favorites and focus the channel list."""
        if (getattr(self, "view_mode", "live") == "vod"
                and favorites.FAVORITES_GROUP in getattr(self, "_vod_keys", ())):
            self.group_list.SetSelection(self._vod_keys.index(favorites.FAVORITES_GROUP))
            self._vod_on_group_select()
            return
        if getattr(self, "view_mode", "live") != "live":
            self._set_view_mode("live")
        if not self._favorite_channels():
            message_box(
                _("You have not added any favorites yet. Select a channel and press "
                  "Ctrl+D to add it."),
                _("Favorites"), wx.OK | wx.ICON_INFORMATION)
            return
        if favorites.FAVORITES_GROUP not in self._group_keys:
            self._refresh_group_ui()
        try:
            index = self._group_keys.index(favorites.FAVORITES_GROUP)
        except ValueError:
            LOG.debug("IPTVClient._go_to_favorites: favorites category is not listed")
            return
        self.group_list.SetSelection(index)
        self._activate_selected_group()

    def _sync_favorite_menu_item(self):
        """Keep the View menu entry saying what it will actually do."""
        item = getattr(self, "favorite_menu_item", None)
        if item is None:
            return
        try:
            item.SetItemLabel(self._shortcut_label(self._favorite_action_label(), "favorite"))
        except Exception:
            LOG.debug("IPTVClient._sync_favorite_menu_item: ignored exception", exc_info=True)

    def _channel_is_epg_exempt(self, channel: Dict[str, str]) -> bool:
        """Detect channels that typically have no EPG (e.g., 24/7 loops).
        We do NOT modify names; this only avoids unnecessary DB lookups/logs.
        Rule: tvg-id empty AND name/group contains '24/7' or '24x7'.
        """
        try:
            tvg_id = (channel.get("tvg-id") or channel.get("tvg_id") or "").strip()
            if tvg_id:
                return False
            name = (channel.get("tvg-name") or channel.get("name") or "").lower()
            group = (channel.get("group-title") or channel.get("group") or "").lower()
            if "24/7" in name or "24x7" in name or "24/7" in group or "24x7" in group:
                return True
        except Exception:
            LOG.debug("IPTVClient._channel_is_epg_exempt: ignored exception", exc_info=True)
        return False

    def start_playlist_load(self, only=None):
        """Kicks off ONLY the playlist loading thread.

        ``only`` (a list of sources) fetches just those again; every other
        playlist keeps the channels and provider session it already has.
        """
        # The categories must say that a load is running, not that the app has
        # no channels.
        self._playlist_loading = True
        keep = None
        if only is not None:
            keep = (list(self.all_channels), dict(getattr(self, "provider_clients", None) or {}),
                    dict(getattr(self, "provider_epg_by_source", None) or {}),
                    dict(getattr(self, "playlist_epg_by_source", None) or {}))
        # A failed source keeps its channels, provider session and M3U guides.
        # A partial refresh carries the same snapshot in `keep`.
        previous = None
        if keep is None:
            previous = {
                "channels": list(self.all_channels),
                "clients": dict(getattr(self, "provider_clients", None) or {}),
                "provider_guides": dict(getattr(self, "provider_epg_by_source", None) or {}),
                "playlist_guides": dict(getattr(self, "playlist_epg_by_source", None) or {}),
            }
        self._playlist_load_token += 1
        self._pending_epg_autostart = True
        self._pending_epg_autostart_token = self._playlist_load_token
        self._cancel_epg_autostart_timer()
        threading.Thread(
            target=self._do_playlist_refresh,
            args=(self._playlist_load_token, only, keep, previous),
            daemon=True
        ).start()

    def _ensure_db_tuned(self):
        """Enable WAL and indices so read lookups don’t stall behind imports."""
        conn = None
        try:
            path = get_db_path()
            if not os.path.exists(path):
                return
            uri = f"file:{path}?cache=shared"
            conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
            cur = conn.cursor()
            if not epg_tables_present(cur):
                return
            cur.execute("PRAGMA journal_mode=WAL;")
            cur.execute("PRAGMA synchronous=NORMAL;")
            cur.execute("PRAGMA temp_store=MEMORY;")
            cur.execute("PRAGMA mmap_size=268435456;")
            cur.execute("PRAGMA cache_size=-65536;")
            cur.execute("PRAGMA wal_autocheckpoint=0;")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_programmes_channel_end ON programmes(channel_id, end);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_programmes_channel_start_end ON programmes(channel_id, start, end);")
            conn.commit()
        except Exception:
            LOG.debug("IPTVClient._ensure_db_tuned: ignored exception", exc_info=True)
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    LOG.debug("IPTVClient._ensure_db_tuned: ignored exception", exc_info=True)

    def _sync_player_menu_from_config(self):
        defplayer = self.config.get("media_player", "Built-in Player")
        self.default_player = defplayer
        for key, attr in self.PLAYER_MENU_ATTRS.items():
            if hasattr(self, attr):
                getattr(self, attr).Check(key == defplayer)
        if hasattr(self, "player_Custom"):
            self.player_Custom.Check(defplayer == "Custom")
        if hasattr(self, "_player_radio_items"):
            for label, item in self._player_radio_items.items():
                item.Check(label == defplayer)

    def _set_announcement_level(self, level: int) -> None:
        self.config["announcement_level"] = level
        save_config(self.config)
        frame = getattr(self, "_internal_player_frame", None)
        if frame is not None:
            frame.announcement_level = level

    def _on_toggle_announce_event(self, event, category: str) -> None:
        self._set_announce_event(category, event.IsChecked())

    def _set_announce_event(self, category: str, enabled: bool) -> None:
        events = dict(self.config.get("announce_events") or {})
        events[category] = bool(enabled)
        self.config["announce_events"] = events
        save_config(self.config)
        frame = getattr(self, "_internal_player_frame", None)
        if frame is not None:
            frame.announce_events = dict(events)

    def _shortcut_label(self, label: str, action: str) -> str:
        return label + "\t" + shortcuts.effective(self.config, "main")[action]

    def _customize_shortcuts(self, _event=None) -> None:
        search = wx.TextEntryDialog(self, _("Find"), _("Keyboard Shortcuts"))
        user_guide.set_help_topic(search, "keyboard-shortcuts")
        try:
            if search.ShowModal() != wx.ID_OK:
                return
            query = search.GetValue()
        finally:
            search.Destroy()
        rows = shortcuts.searchable_commands(self.config, query, translate=_)
        if not rows:
            message_box(_("Not Found"), _("Keyboard Shortcuts"), wx.OK | wx.ICON_INFORMATION)
            return
        actions = [(context, action, name) for context, action, name, _label in rows]
        labels = [row[3] for row in rows]
        dlg = wx.SingleChoiceDialog(self, _("Choose a command to change:"),
                                    _("Keyboard Shortcuts"), labels)
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            context, action, name = actions[dlg.GetSelection()]
        finally:
            dlg.Destroy()
        current = shortcuts.effective(self.config, context)[action]
        entry = wx.TextEntryDialog(self,
                                   _("Enter a shortcut (leave blank to restore the default):"),
                                   _("Keyboard Shortcuts"), current)
        try:
            if entry.ShowModal() != wx.ID_OK:
                return
            value = entry.GetValue()
        finally:
            entry.Destroy()
        try:
            shortcuts.set_shortcut(self.config, context, action, value)
        except ValueError as err:
            message_box(str(err), _("Keyboard Shortcuts"), wx.OK | wx.ICON_WARNING)
            return
        save_config(self.config)
        message_box(_("Shortcut saved. Restart the app to use it."),
                    _("Keyboard Shortcuts"), wx.OK | wx.ICON_INFORMATION)

    def _export_settings(self, _event=None) -> None:
        self._export_full_settings(_event)

    def _import_settings(self, _event=None) -> None:
        self._import_full_settings(_event)

    def on_menu_open(self, event):
        from options import load_config
        loaded = load_config()
        self.config.clear()
        self.config.update(loaded)
        self.config["shutdown_after_recordings"] = self._shutdown_after_recordings
        channel_preferences.configure(self.config)
        self._sync_player_menu_from_config()
        for level, item in enumerate(getattr(self, "_announcement_items", ())):
            item.Check(level == self.config.get("announcement_level", 2))
        for item, category in getattr(self, "_announce_event_items", ()):
            item.Check(announce_event_enabled(self.config, category))
        # The config was just replaced, so anything cached out of it is re-read.
        self._sync_favorites_from_config()
        self._update_recording_menu_state()
        self._sync_player_controls_menu()
        item = getattr(self, "show_downloads_item", None)
        if item is not None:
            try:
                item.Enable(bool(getattr(self, "_catchup_downloads", None)))
            except Exception:
                LOG.debug("IPTVClient.on_menu_open: ignored exception", exc_info=True)
        # The playlist list may have changed on disk; keep the scope picker in
        # step (its stored selection may also have been replaced or removed).
        self.playlist_scope = self.config.get("playlist_scope", ALL_PLAYLISTS_SCOPE)
        if not isinstance(self.playlist_scope, str):
            self.playlist_scope = ALL_PLAYLISTS_SCOPE
        self._fill_playlist_scope_combo()
        self._sync_favorite_menu_item()
        item = getattr(self, "_shutdown_after_item", None)
        if item is not None:
            try:
                item.Check(self._shutdown_after_recordings)
            except Exception:
                LOG.debug("IPTVClient.on_menu_open: ignored exception", exc_info=True)
        if hasattr(self, "min_to_tray_item"):
            self.minimize_to_tray = bool(self.config.get("minimize_to_tray", False))
            self.min_to_tray_item.Check(self.minimize_to_tray)
        self.show_player_on_enter = self._bool_pref(self.config.get("show_player_on_enter", True), default=True)
        if hasattr(self, "show_player_on_enter_item"):
            try:
                self.show_player_on_enter_item.Check(self.show_player_on_enter)
            except Exception:
                LOG.debug("IPTVClient.on_menu_open: ignored exception", exc_info=True)
        self.show_channel_url = self._bool_pref(self.config.get("show_channel_url", True), default=True)
        if hasattr(self, "show_channel_url_item"):
            try:
                self.show_channel_url_item.Check(self.show_channel_url)
            except Exception:
                LOG.debug("IPTVClient.on_menu_open: ignored exception", exc_info=True)
        self.auto_check_updates = self._bool_pref(self.config.get("auto_check_updates", True), default=True)
        if hasattr(self, "auto_check_updates_item"):
            try:
                self.auto_check_updates_item.Check(self.auto_check_updates)
            except Exception:
                LOG.debug("IPTVClient.on_menu_open: ignored exception", exc_info=True)
        event.Skip()

    def start_refresh_timer(self):
        if self.refresh_timer is None:
            self.refresh_timer = wx.Timer(self)
            self.Bind(wx.EVT_TIMER, self.on_timer_refresh, self.refresh_timer)
        else:
            self.refresh_timer.Stop()
        hours = viewing_tools.refresh_hours(self.config.get("playlist_refresh_hours"))
        if hours:
            self.refresh_timer.Start(hours * 60 * 60 * 1000, wx.TIMER_CONTINUOUS)

    def on_timer_refresh(self, event):
        # This full cycle can be triggered by the timer.
        self.start_playlist_load()

    def _do_playlist_refresh(self, refresh_token: int, only=None, keep=None, previous=None):
        """
        Loads playlists from cache for a fast UI update, then refreshes from the network.
        Crucially, it only starts the EPG import *after* playlists are loaded.
        """
        playlist_sources = self.config.get("playlists", [])
        # Ensure all provider entries have persistent IDs so we can track clients.
        mutated = False
        for src in playlist_sources:
            if isinstance(src, dict) and not src.get("id"):
                src["id"] = generate_provider_id()
                mutated = True
        if mutated:
            self.config["playlists"] = playlist_sources
            save_config(self.config)

        channels_by_group: Dict[str, List[Dict[str, str]]] = {}
        all_channels: List[Dict[str, str]] = []
        valid_caches = set()
        seen_channel_keys = set()
        previous = previous or {}
        previous_channels = list(keep[0]) if keep else list(previous.get("channels") or [])
        previous_clients = dict(keep[1]) if keep else dict(previous.get("clients") or {})        # The channels each source had before this load. A source that cannot
        # be fetched keeps them: a playlist that vanishes because one download
        # failed is worse than a playlist that is one refresh out of date.
        previous_by_scope: Dict[str, List[Dict[str, str]]] = {}
        for ch in previous_channels:
            scope_id = ch.get("playlist-id")
            if scope_id:
                previous_by_scope.setdefault(scope_id, []).append(ch)
        failed_sources: List[str] = []

        def collect(channels, scope_id, seen, by_group, collected):
            for channel in channels:
                key = (scope_id, channel.get("name", ""), channel.get("url", ""), channel.get("provider-id", ""))
                if channel.get("provider-type") == "stalker":
                    key += (programme_reminders.portal_identity(channel),)
                if key in seen:
                    continue
                seen.add(key)
                group = channel.get("group") or "Uncategorized"
                if not isinstance(group, str):
                    # Older results may still hold numeric provider genre IDs.
                    group = str(group)
                    channel = dict(channel, group=group)
                if scope_id:
                    channel["playlist-id"] = scope_id
                by_group.setdefault(group, []).append(channel)
                collected.append(channel)

        # Fast prefill from parsed caches (no network) so UI shows something immediately.
        prefilled_by_group: Dict[str, List[Dict[str, str]]] = {}
        prefilled_all: List[Dict[str, str]] = []
        prefill_seen = set()
        cached_by_scope = {}

        # (hash, channels) already read from a parsed-cache file during prefill, keyed by
        # that file's path. On the common "nothing changed" launch, fetch_and_process_playlist
        # below re-derives the same path and, once it has the freshly-fetched text_hash, can
        # reuse this instead of re-reading + re-decoding the same (potentially huge) JSON file.
        prefill_loaded: Dict[str, Tuple[Optional[str], List[Dict[str, str]]]] = {}

        def _cached_channels_for(parsed_cache, text_hash, provider_meta):
            entry = prefill_loaded.get(parsed_cache)
            if entry is not None:
                stored_hash, stored_channels = entry
                return stored_channels if stored_hash == text_hash else None
            return self._load_cached_playlist(parsed_cache, text_hash, provider_meta)

        def _prefill_from_cache(src) -> None:
            parsed_cache = None
            provider_meta = None
            if isinstance(src, dict):
                stype = (src.get("type") or "").lower()
                provider_id = src.get("id") or src.get("provider_id")
                if stype in ("xtream", "stalker"):
                    cache_key = provider_id or f"{stype}:{src.get('base_url') or src.get('url') or ''}:{src.get('username', '')}"
                    parsed_cache = self._parsed_cache_path_for_key(f"provider:{cache_key}")
                    provider_meta = {"provider-type": stype, "provider-id": provider_id}
            elif isinstance(src, str) and src.startswith(("http://", "https://")):
                parsed_cache = self._parsed_cache_path_for_key(src)
            elif isinstance(src, str) and os.path.exists(src):
                parsed_cache = self._parsed_cache_path_for_key(f"file:{os.path.abspath(src)}")
            if not parsed_cache or not os.path.exists(parsed_cache):
                return
            stored_hash, cached = self._read_cached_playlist_file(parsed_cache)
            if not cached:
                return
            self._apply_cached_provider_meta(cached, provider_meta)
            prefill_loaded[parsed_cache] = (stored_hash, cached)
            # Tag each channel with the playlist it came from so the playlist
            # scope combo can show a single playlist's categories.
            scope_id = _source_scope_id(src)
            cached_by_scope[scope_id] = cached
            collect(cached, scope_id, prefill_seen, prefilled_by_group, prefilled_all)

        # A partial refresh leaves the channels on screen until it is done.
        for _src in (playlist_sources if only is None else ()):
            _prefill_from_cache(_src)

        if prefilled_all:
            def apply_prefill(pref_by_group, pref_all):
                if refresh_token != self._playlist_load_token:
                    return
                self.channels_by_group = pref_by_group
                self.all_channels = pref_all
                invalidate_index = getattr(self, "_invalidate_playlist_index", None)
                if invalidate_index is not None:
                    invalidate_index()
                invalidate_match_index = getattr(self, "_invalidate_program_match_index", None)
                if invalidate_match_index is not None:
                    invalidate_match_index()
                else:
                    self._program_match_cache = None  # holds the old channel list
                IPTVClient._warm_program_match_index(self)
                self._invalidate_favorites_cache()
                self._fill_playlist_scope_combo()
                if self.view_mode != "vod":
                    self._refresh_group_ui()
                warm_index = getattr(self, "_warm_playlist_index_background", None)
                if warm_index is not None:
                    warm_index()

            wx.CallAfter(apply_prefill, prefilled_by_group, prefilled_all)

        # We will collect these from the workers
        provider_clients_local: Dict[str, object] = {}
        provider_guides = dict(keep[2] if keep else previous.get("provider_guides", {}))
        previous_playlist_epg: Dict[str, List[str]] = keep[3] if keep else previous.get("playlist_guides", {})
        fetched_playlist_epg: Dict[str, List[str]] = {}

        def fetch_and_process_playlist(src):
            # Playlist parsing can hold the GIL for large M3U files. Lower the
            # worker's OS CPU/I/O priority so browsing remains responsive while
            # a refresh is downloading and parsing providers in parallel.
            _lower_current_thread_priority()
            result = {
                "channels": [],
                "clients": {},
                "epg_sources": None,  # Unchanged until a provider is refreshed successfully.
                # None unless this load read the playlist's text.
                "playlist_epg_sources": None,
                "valid_cache": None,
                "error": None
            }
            if only is not None and src not in only:
                scope_id = _source_scope_id(src)
                kept = [ch for ch in keep[0] if scope_id and ch.get("playlist-id") == scope_id]
                if kept:  # else it never loaded: fetch it like the rest
                    result["channels"] = kept
                    if isinstance(src, dict):
                        pid = src.get("id") or src.get("provider_id")
                        if pid in keep[1]:
                            result["clients"][pid] = keep[1][pid]
                    elif isinstance(src, str) and src.startswith(("http://", "https://")):
                        result["valid_cache"] = get_cache_path_for_url(src)
                    return result
            try:
                if isinstance(src, dict):
                    stype = (src.get("type") or "").lower()
                    provider_id = src.get("id") or src.get("provider_id")
                    if stype == "xtream":
                        cfg = XtreamCodesConfig(
                            base_url=src.get("base_url") or src.get("url") or "",
                            username=src.get("username", ""),
                            password=src.get("password", ""),
                            stream_type=src.get("stream_type", "m3u_plus"),
                            output=src.get("output", "ts"),
                            name=src.get("name"),
                            auto_epg=bool(src.get("auto_epg", True)),
                            provider_id=provider_id
                        )
                        client = XtreamCodesClient(cfg)
                        text = client.fetch_playlist()
                        text_hash = self._playlist_text_hash(text)
                        cache_key = provider_id or f"xtream:{cfg.base_url}:{cfg.username}"
                        parsed_cache = self._parsed_cache_path_for_key(f"provider:{cache_key}")
                        provider_meta = {"provider-type": "xtream", "provider-id": provider_id}
                        
                        channels = None
                        if parsed_cache and text_hash:
                            channels = _cached_channels_for(parsed_cache, text_hash, provider_meta)
                        if channels is None:
                            channels = self._parse_m3u_return(text, provider_info=provider_meta)
                            if parsed_cache and text_hash:
                                self._store_cached_playlist_async(parsed_cache, text_hash,
                                                                 channels, provider_meta)
                        
                        result["channels"] = channels or []
                        result["clients"][provider_id] = client
                        result["epg_sources"] = [epg for epg in client.epg_urls() if epg] if cfg.auto_epg else []

                    elif stype == "stalker":
                        cfg = StalkerPortalConfig(
                            base_url=src.get("base_url") or src.get("url") or "",
                            username=src.get("username", ""),
                            password=src.get("password", ""),
                            mac=src.get("mac", ""),
                            name=src.get("name"),
                            auto_epg=bool(src.get("auto_epg", True)),
                            provider_id=provider_id
                        )
                        client = StalkerPortalClient(cfg)
                        channels, epgs = client.fetch_channels()
                        for ch in channels:
                            ch.setdefault("provider-id", provider_id)
                            ch.setdefault("provider-type", "stalker")
                        
                        result["channels"] = channels
                        result["clients"][provider_id] = client
                        result["epg_sources"] = [epg for epg in epgs if epg] if cfg.auto_epg else []
                    else:
                        pass # Unknown dict source
                    return result

                # Plain playlist path or URL
                if isinstance(src, str) and src.startswith(("http://", "https://")):
                    cache_path = get_cache_path_for_url(src)
                    parsed_cache = self._parsed_cache_path_for_key(src)
                    result["valid_cache"] = cache_path
                    
                    download = True
                    if os.path.exists(cache_path):
                        age = (datetime.datetime.now() - datetime.datetime.fromtimestamp(os.path.getmtime(cache_path))).total_seconds()
                        if age < 15 * 60:
                            download = False

                    text = ""
                    if download:
                        with urllib.request.urlopen(
                            urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"}), timeout=60
                        ) as resp:
                            raw = resp.read()
                            try:
                                # utf-8-sig strips a leading BOM if present; otherwise == utf-8.
                                text = raw.decode("utf-8-sig")
                            except UnicodeDecodeError:
                                text = raw.decode("latin-1", "ignore")
                        atomic_write_text(cache_path, text)
                    else:
                        with open(cache_path, "r", encoding="utf-8", errors="ignore") as f:
                            text = f.read()
                            
                    result["playlist_epg_sources"] = _playlist_header_epg_urls(text)
                    text_hash = self._playlist_text_hash(text)

                    channels = None
                    if parsed_cache and text_hash:
                        channels = _cached_channels_for(parsed_cache, text_hash, provider_meta=None)
                    if channels is None:
                        started = time.monotonic()
                        channels = self._parse_m3u_return(text, provider_info=None)
                        LOG.info("Playlist parsed: %d channels in %.1f s",
                                 len(channels), time.monotonic() - started)
                        if parsed_cache and text_hash:
                            self._store_cached_playlist_async(parsed_cache, text_hash,
                                                             channels, provider_meta=None)

                    result["channels"] = channels or []

                elif isinstance(src, str):
                    # utf-8-sig: a file that starts with a byte order mark
                    # would otherwise open with a garbage channel and lose the
                    # header's attributes.
                    with open(src, "r", encoding="utf-8-sig", errors="ignore") as f:
                        text = f.read()
                    result["playlist_epg_sources"] = _playlist_header_epg_urls(text)
                    text_hash = self._playlist_text_hash(text)
                    cache_key = f"file:{os.path.abspath(src)}"
                    parsed_cache = self._parsed_cache_path_for_key(cache_key)
                    
                    channels = None
                    if parsed_cache and text_hash:
                        channels = _cached_channels_for(parsed_cache, text_hash, provider_meta=None)
                    if channels is None:
                        channels = self._parse_m3u_return(text, provider_info=None)
                        if parsed_cache and text_hash:
                            self._store_cached_playlist_async(parsed_cache, text_hash,
                                                             channels, provider_meta=None)

                    result["channels"] = channels or []
                else:
                    pass # Invalid source
            except Exception as e:
                result["error"] = str(e)
                if isinstance(src, dict):
                    source_label = src.get("name") or src.get("base_url") or src.get("url") or ""
                else:
                    source_label = src
                LOG.warning("Could not fetch playlist %s: %s", source_label, e)
                # The source keeps the channels and the provider session it
                # had: a playlist that disappears because one download failed
                # is worse than one that is a single refresh out of date.
                scope_id = _source_scope_id(src)
                result["channels"] = previous_by_scope.get(scope_id) or cached_by_scope.get(scope_id, ())
                if isinstance(src, dict):
                    pid = src.get("id") or src.get("provider_id")
                    if pid in previous_clients:
                        result["clients"][pid] = previous_clients[pid]

            return result

        # Execute in parallel (fetching AND parsing) with a CPU-friendly cap.
        source_count = len(playlist_sources)
        cpu_count = os.cpu_count() or 2
        worker_cap = max(2, cpu_count // 2)
        max_workers = min(source_count if source_count else 1, worker_cap, 4)
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(fetch_and_process_playlist, src): src for src in playlist_sources}
            for future in concurrent.futures.as_completed(futures):
                src = futures[future]
                res = future.result()
                failed = res["error"] is not None
                if failed:
                    failed_sources.append(src)
                    if not res["channels"]:
                        continue
                    # The source kept the channels it had, but its downloaded
                    # copy is stale: it must not count as a fresh cache.
                    res["valid_cache"] = None

                if res["valid_cache"]:
                    valid_caches.add(res["valid_cache"])
                
                provider_clients_local.update(res["clients"])
                scope_id = _source_scope_id(src)
                if isinstance(src, dict) and not failed and res["epg_sources"] is not None:
                    provider_guides[scope_id] = res["epg_sources"]
                # A playlist fetched in this load replaces its own header guides
                # (even with none, when its header dropped them); one kept from
                # the previous load during a partial refresh keeps them.
                if isinstance(src, str) and not failed and res["playlist_epg_sources"] is not None:
                    fetched_playlist_epg[src] = list(res["playlist_epg_sources"])
                
                collect(res["channels"], scope_id, seen_channel_keys, channels_by_group, all_channels)

        provider_guides = {
            scope: provider_guides[scope]
            for src in playlist_sources if isinstance(src, dict) and src.get("auto_epg", True)
            if (scope := _source_scope_id(src)) in provider_guides
        }
        provider_epg_sources = list(dict.fromkeys(epg for guides in provider_guides.values() for epg in guides))

        def finish_playlist_load_and_start_background_tasks():
            # A stale background load (e.g. the refresh timer firing during a slow
            # initial load) must not clobber newer channels/EPG sources.
            if refresh_token != self._playlist_load_token:
                return
            started = time.monotonic()
            self.channels_by_group = channels_by_group
            self.all_channels = all_channels
            invalidate_index = getattr(self, "_invalidate_playlist_index", None)
            if invalidate_index is not None:
                invalidate_index()
            # The load is over: the categories can say what there is (or that
            # there is nothing) now.
            self._playlist_loading = False
            invalidate_match_index = getattr(self, "_invalidate_program_match_index", None)
            if invalidate_match_index is not None:
                invalidate_match_index()
            else:
                self._program_match_cache = None  # holds the old channel list
            self._invalidate_favorites_cache()
            self.provider_clients = provider_clients_local
            self.provider_epg_by_source = provider_guides
            self.provider_epg_sources = provider_epg_sources
            self.playlist_epg_by_source, self.playlist_epg_sources = _merge_playlist_header_guides(
                previous_playlist_epg, fetched_playlist_epg, playlist_sources)
            self.reload_epg_sources()
            self._pending_epg_autostart = True
            self._pending_epg_autostart_token = refresh_token
            # A reload invalidates any previously built VOD catalogue.
            IPTVClient._invalidate_vod_catalog(self)
            self._fill_playlist_scope_combo()
            if self.view_mode == "vod":
                # The catalogue being built belongs to the playlist that was
                # just replaced, so it must not be shown.
                self._load_vod_catalog(supersede=True)
            else:
                self._refresh_group_ui()
            warm_index = getattr(self, "_warm_playlist_index_background", None)
            if warm_index is not None:
                warm_index()
            self._cleanup_cache_and_channels(valid_caches)
            done = getattr(self, "_announce_playlists_refreshed", None)
            failed = getattr(self, "_announce_playlists_refresh_failed", None)
            self._announce_playlists_refreshed = None
            self._announce_playlists_refresh_failed = None
            if failed_sources and failed:
                # The refresh was announced as done, but a source failed: say
                # so, or the user believes a stale playlist was updated.
                self._speak(failed)
            elif done:
                self._speak(done)
            # Now that playlists are loaded, start the other processes.
            self.start_refresh_timer()
            play_last = getattr(self, "_play_last_channel_at_start", None)
            if play_last is not None:
                play_last()
            self._schedule_auto_update_check()
            LOG.info("Playlist load finished: %d channels applied in %.1f s",
                     len(all_channels), time.monotonic() - started)
            # The match index is built here, not before the channel list is
            # applied: it is seconds of work, and it competes with the GUI
            # thread for the interpreter lock. The user waits for the list.
            IPTVClient._warm_program_match_index(self)
            scan_searches = getattr(self, '_scan_saved_searches', None)
            if callable(scan_searches):
                self._invalidate_saved_searches()
                wx.CallAfter(scan_searches)

        wx.CallAfter(finish_playlist_load_and_start_background_tasks)


    def _cleanup_cache_and_channels(self, valid_caches):
        cache_dir = get_cache_dir()
        try:
            files = [os.path.join(cache_dir, f) for f in os.listdir(cache_dir) if f.endswith(".m3u")]
        except Exception:
            return
        for f in files:
            if f not in valid_caches:
                try:
                    os.remove(f)
                except Exception:
                    LOG.debug("IPTVClient._cleanup_cache_and_channels: ignored exception", exc_info=True)


        # Intentionally do not event.Skip() to avoid duplicate handling.

    def _on_channel_key_down(self, event):
        # A keypress in the channel list is interaction: gate-held
        # background work (publication batches, refreshes) yields to it.
        _gate = getattr(self, "_work_gate", None)
        if _gate is not None:
            _gate.note_interaction()
        key = event.GetKeyCode()
        if key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self.play_selected(show_internal_player=self.show_player_on_enter)
            return  # swallow to prevent beep/focus issues
        if key in (wx.WXK_DELETE, wx.WXK_NUMPAD_DELETE) and not event.HasAnyModifiers():
            if self._remove_favorite_selected():
                return
        event.Skip()

    def _remove_favorite_selected(self) -> bool:
        """Del: take the selected channel out of Favorites. False if it is not one."""
        channel = self._selected_channel()
        if not channel or not self._is_favorite(channel):
            return False
        self._toggle_favorite(channel)
        return True

    def _on_url_display_key(self, event):
        if event.GetKeyCode() == wx.WXK_TAB and event.ShiftDown():
            self.episode_description_field.SetFocus()
            return
        if event.GetKeyCode() == wx.WXK_TAB and not event.HasAnyModifiers():
            # Last control of the ring: hand Tab to normal traversal so it
            # wraps to the playlist-scope combo, which Shift+Tab undoes.
            self._navigate_forward(self.url_display)
            return
        event.Skip()

    def _on_episode_description_key(self, event):
        if event.GetKeyCode() == wx.WXK_TAB and event.ShiftDown():
            # Straight back to the channel the description belongs to. Going
            # to the stream-URL field instead was both the wrong direction
            # now that the description comes first, and a dead end whenever
            # the URL field is switched off: SetFocus on a hidden control
            # does nothing at all, so Shift+Tab simply stopped working.
            self.channel_list.SetFocus()
            return
        if event.GetKeyCode() == wx.WXK_TAB and not event.HasAnyModifiers():
            if self.show_channel_url:
                self.url_display.SetFocus()
            else:
                self._navigate_forward(self.episode_description_field)
            return
        event.Skip()

    @staticmethod
    def _navigate_forward(ctrl) -> None:
        """Hand Tab back to wx traversal from the last control in the ring."""
        ctrl.Navigate(wx.NavigationKeyEvent.IsForward
                      | wx.NavigationKeyEvent.FromTab)

    def _set_episode_description(self, text: str) -> None:
        """Update the Tab-reachable episode description field, when present.

        Empty descriptions get the shared "no description" placeholder so
        the field always reads as something deliberate, never silent.
        """
        field = getattr(self, "episode_description_field", None)
        if field is None:
            return
        text = (text or "").strip()
        if not text:
            text = _("No description available for this programme.")
        if field.GetValue() != text:
            field.SetValue(text)

    def _on_channel_context_menu(self, event):
        if not self.displayed:
            return
        pos = event.GetPosition()
        idx = self.channel_list.GetSelection()
        if pos != wx.DefaultPosition and not (pos.x == -1 and pos.y == -1):
            try:
                local = self.channel_list.ScreenToClient(pos)
                hit = self.channel_list.HitTest(local) if hasattr(self.channel_list, "HitTest") else (-1,)
                hit_idx = hit[0] if isinstance(hit, tuple) else hit
                if hit_idx not in (None, -1) and 0 <= hit_idx < len(self.displayed):
                    self.channel_list.SetSelection(hit_idx)
                    self.channel_list.SetFocus()
                    idx = hit_idx
            except Exception:
                LOG.debug("IPTVClient._on_channel_context_menu: ignored exception", exc_info=True)
        if idx == wx.NOT_FOUND and self.channel_list.GetCount():
            self.channel_list.SetSelection(0)
            idx = 0
        if idx == wx.NOT_FOUND or idx >= len(self.displayed):
            return
        item = self.displayed[idx]
        channel = None
        if item.get("type") == "channel":
            channel = item.get("data")
        elif item.get("type") == "epg":
            channel = self._find_channel_for_epg(item.get("data", {}))
        elif item.get("type") == "vod_series":
            self._show_series_context_menu(item["data"])
            return
        if not channel:
            return
        menu = wx.Menu()
        play_item = menu.Append(wx.ID_ANY, _("Play"))
        menu.Bind(wx.EVT_MENU, lambda evt: self.play_selected(), play_item)

        fav_item = menu.Append(wx.ID_ANY, self._favorite_action_label(channel))
        menu.Bind(wx.EVT_MENU, lambda evt, ch=channel: self._toggle_favorite(ch), fav_item)

        if self.recorder.is_recording(self._channel_record_key(channel)):
            rec_item = menu.Append(wx.ID_ANY, _("Cancel Download") if channel.get("kind") == vod.KIND_MOVIE
                                   else _("Stop Recording"))
        else:
            rec_item = menu.Append(wx.ID_ANY, _("Download") if channel.get("kind") == vod.KIND_MOVIE
                                   else _("Record"))
        menu.Bind(wx.EVT_MENU, lambda evt, ch=channel: self._record_channel(ch), rec_item)
        self._add_vod_details_item(menu, channel)

        if item.get("type") == "epg":
            reminder_item = menu.Append(wx.ID_ANY, _("Set Reminder..."))
            menu.Bind(wx.EVT_MENU, lambda evt, ch=channel, prog=item.get("data", {}):
                      self._set_programme_reminder(ch, prog), reminder_item)
            sched_item = menu.Append(wx.ID_ANY, _("Schedule Recording"))
            menu.Bind(
                wx.EVT_MENU,
                lambda evt, ch=channel, prog=item.get("data", {}): self._schedule_program_recording(ch, prog),
                sched_item,
            )
        elif not self._channel_is_epg_exempt(channel) and channel.get("kind") != vod.KIND_MOVIE:
            # A channel row is just as useful a starting point as a search result:
            # open its upcoming guide so the user can choose the programme first.
            sched_item = menu.Append(wx.ID_ANY, _("Schedule Recording..."))
            menu.Bind(wx.EVT_MENU, lambda evt, ch=channel: self._schedule_channel_recording(ch), sched_item)

        if not self._channel_is_epg_exempt(channel) and channel.get("kind") != vod.KIND_MOVIE:
            epg_item = menu.Append(wx.ID_ANY, _("View EPG..."))
            menu.Bind(wx.EVT_MENU, lambda evt, ch=channel: self._view_channel_epg(ch), epg_item)

        if self._channel_has_catchup(channel):
            catch_item = menu.Append(wx.ID_ANY, _("Catch-up"))
            menu.Bind(wx.EVT_MENU, lambda evt, ch=channel: self._open_catchup_dialog(ch), catch_item)
        try:
            self.channel_list.PopupMenu(menu)
        finally:
            menu.Destroy()

    def _view_channel_epg(self, channel: Dict[str, str]):
        def fetch_and_show():
            try:
                db = EPGDatabase(get_db_path(), readonly=True)
                if getattr(db, "_missing_columns", None):
                    db.close()
                    wx.CallAfter(self._offer_epg_schema_repair)
                    return
                # From the programme on air now to as far as the guide goes.
                # Finished programmes belong to Catch-up; listed here they
                # only offered recordings that could never happen.
                now = datetime.datetime.now(datetime.timezone.utc)
                programmes = db.get_schedule(channel, now, now + _CHANNEL_EPG_HORIZON)
                db.close()
                
                wx.CallAfter(lambda: self._show_epg_dialog(channel, channel.get("name", ""), programmes))
            except Exception as e:
                wx.CallAfter(lambda err=e: message_box(_("Error fetching EPG: {error}").format(error=err), _("Error"), wx.OK | wx.ICON_ERROR))

        threading.Thread(target=fetch_and_show, daemon=True).start()

    def _offer_epg_schema_repair(self):
        """The EPG database predates this build's schema; offer to rebuild it.

        A read-only open cannot add missing columns, so an old database used
        to die with "no such column" in every EPG view until an import ran.
        One clear dialog with a working fix beats that.
        """
        answer = message_box(
            _("The EPG database was created by an older version and is missing "
              "newer fields. Import the guide again to update it?\n\n"
              "(Without this, the EPG views cannot show programme descriptions.)"),
            _("EPG Database Update Needed"), wx.YES_NO | wx.ICON_QUESTION)
        if answer != wx.YES:
            return
        # Was ``threading.Thread(target=self._refresh_epg)`` - a method that has
        # never existed, so accepting the repair raised AttributeError and did
        # nothing at all. The importer already owns its own worker thread.
        if not self.start_epg_import_background(force=True, notify=True):
            message_box(_("The EPG import could not be started."), _("Import Failed"),
                        wx.OK | wx.ICON_WARNING)

    def _schedule_channel_recording(self, channel: Dict[str, str]):
        """Let a channel-row user choose an upcoming EPG programme to record."""
        db_path = get_db_path()
        if not epg_database_has_programmes(db_path):
            # The guide database is empty or missing, so a week-long query can
            # only ever come back empty. Explain how to fix that rather than
            # showing an empty "no programme" window that reads like the
            # feature itself found nothing.
            message_box(
                _("No programme guide has been imported yet, so there is "
                  "nothing to schedule from.\n\nImport a guide first (File > "
                  "EPG Manager, then File > Import EPG to DB), then "
                  "try scheduling again."),
                _("Schedule Recording"), wx.OK | wx.ICON_WARNING)
            return

        def fetch_and_show():
            try:
                db = EPGDatabase(get_db_path(), readonly=True)
                try:
                    now = datetime.datetime.now(datetime.timezone.utc)
                    programmes = db.get_schedule(channel, now, now + datetime.timedelta(days=7))
                finally:
                    db.close()
                wx.CallAfter(lambda: self._show_epg_dialog(
                    channel, self._channel_display_name(channel), programmes))
            except Exception as err:
                wx.CallAfter(lambda error=err: message_box(
                    _("Error fetching EPG: {error}").format(error=error),
                    _("Error"), wx.OK | wx.ICON_ERROR))

        threading.Thread(target=fetch_and_show, daemon=True).start()

    # ------------------------------------------------------------------ #
    # Recording                                                          #
    # ------------------------------------------------------------------ #
    def _selected_channel(self) -> Optional[Dict[str, str]]:
        """Return the channel for the current list selection, or None."""
        i = self.channel_list.GetSelection()
        if not (0 <= i < len(self.displayed)):
            return None
        item = self.displayed[i]
        if item.get("type") == "channel":
            return item.get("data")
        if item.get("type") == "epg":
            return self._find_channel_for_epg(item.get("data", {}))
        return None

    def _channel_record_key(self, channel: Dict[str, str]) -> str:
        """Stable identity for a channel (the resolved stream URL can change per resolve)."""
        provider_data = channel.get("provider-data") or ""
        if isinstance(provider_data, dict):
            try:
                provider_data = json.dumps(provider_data, sort_keys=True, default=str)
            except Exception:
                provider_data = str(provider_data)
        parts = [
            channel.get("provider-type") or "",
            channel.get("provider-id") or "",
            channel.get("stream-id") or channel.get("stream_id") or "",
            channel.get("url") or "",
            provider_data or "",
            channel.get("name") or channel.get("tvg-name") or channel.get("tvg_name") or "",
        ]
        return "|".join(str(part) for part in parts if part)

    def _channel_display_name(self, channel: Dict[str, str]) -> str:
        return (channel.get("name")
                or channel.get("tvg-name")
                or channel.get("tvg_name")
                or channel.get("tvg-id")
                or channel.get("tvg_id")
                or _("IPTV Stream"))

    def _remember_played_channel(self, channel: Optional[Dict[str, str]]) -> None:
        key = favorites.history_key(channel)
        if not key:
            return
        recent = favorites.normalize(getattr(self, "recent_channel_keys", []))
        if recent and recent[0] == key:
            return
        aliases = {key, favorites.legacy_channel_key(channel)}
        self.recent_channel_keys = ([key] + [item for item in recent if item not in aliases])[:20]
        self.config["recent_channels"] = self.recent_channel_keys
        save_config(self.config)

    def _recent_channels(self) -> List[Dict[str, str]]:
        return favorites.history_channels(self.recent_channel_keys, self.all_channels)

    def _play_live_channel(self, channel: Dict[str, str]) -> None:
        def ready(url, _catchup):
            self._launch_stream(url, self._channel_display_name(channel), stream_kind="live",
                                channel=channel)
        IPTVClient._resolve_for_playback(self, channel, None, ready)

    def _cancel_pending_portal_playback(self):
        self._playback_request = None
        worker = getattr(self, '_portal_playback_worker', None)
        if worker is not None:
            worker.cancel()

    def _resolve_for_playback(self, channel, show, ready, *, archive=False, on_error=None):
        """Resolve the selection and release advisory probes before opening media."""
        request = self._playback_request = object()

        def current():
            return self._playback_request is request and not getattr(self, "_closing_application", False)

        def resolve():
            if show and (archive or self._channel_has_catchup(channel)):
                return self._resolve_show_url(channel, show)
            return self._resolve_live_url(channel), False

        def deliver(result, error):
            if not current():
                return
            if error is not None:
                self._playback_request = None
                if on_error is not None:
                    on_error(error)
                else:
                    message_box(_("Could not resolve stream URL:\n{error}").format(error=error),
                                _("Playback Error"), wx.OK | wx.ICON_ERROR)
                return

            def play():
                if current():
                    self._playback_request = None
                    ready(*result)

            try:
                retiring = IPTVClient._retire_media_probes(self, channel)
            except RuntimeError as err:
                deliver(None, err)
                return
            if retiring is None:
                play()
            else:
                def released(result):
                    error = result.exception()
                    if error is None:
                        wx.CallAfter(play)
                    else:
                        wx.CallAfter(deliver, None, error)
                retiring.add_done_callback(released)

        worker = getattr(self, "_portal_playback_worker", None)
        if channel.get("provider-type") == "stalker":
            from background_tasks import LatestTask
            if worker is None:
                worker = self._portal_playback_worker = LatestTask(wx.CallAfter, parallelism=2)
            self._show_playing_info(_("Connecting to {channel}…").format(channel=self._channel_display_name(channel)))
            try:
                worker.submit(lambda canceled: None if canceled() else resolve(), deliver)
            except RuntimeError as error:
                deliver(None, error)
        else:
            if worker is not None:
                worker.cancel()
            try:
                result = resolve()
            except Exception as error:
                deliver(None, error)
            else:
                deliver(result, None)

    def _play_previous_channel(self, _event=None) -> None:
        recent = favorites.history_channels(self.recent_channel_keys[1:], self.all_channels)
        if not recent:
            message_box(_("No previous channel is available."), _("Previous Channel"),
                        wx.OK | wx.ICON_INFORMATION)
            return
        self._play_live_channel(recent[0])

    def _show_recent_channels(self, _event=None) -> None:
        recent = self._recent_channels()
        if not recent:
            message_box(_("No recently watched channels are available."),
                        _("Recently Watched"), wx.OK | wx.ICON_INFORMATION)
            return
        dlg = wx.SingleChoiceDialog(self, _("Choose a channel to play:"),
                                    _("Recently Watched"),
                                    favorites.history_labels(recent, {
                                        _source_scope_id(src): self._scope_choice_label(src)
                                        for src in self._scoped_sources()}))
        try:
            if dlg.ShowModal() == wx.ID_OK:
                self._play_live_channel(recent[dlg.GetSelection()])
        finally:
            dlg.Destroy()

    def _go_to_channel_number(self, _event=None) -> None:
        channels = self.scoped_all_channels()
        if not channels:
            return
        dlg = wx.TextEntryDialog(self, _("Enter a channel number:"),
                                 _("Go to Channel Number"))
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            value = dlg.GetValue().strip()
        finally:
            dlg.Destroy()
        digits = channel_number(value)
        if not digits:
            message_box(_("Enter a positive channel number."),
                        _("Go to Channel Number"), wx.OK | wx.ICON_WARNING)
            return
        matches = [ch for ch in channels if viewing_tools.number_of(ch) == digits]
        if len(matches) > 1:
            aliases = {_source_scope_id(src): self._scope_choice_label(src)
                       for src in self._scoped_sources()}
            labels = favorites.history_labels(matches, aliases)
            if len({label.casefold() for label in labels}) != len(labels):
                labels = [f"{index}. {label}" for index, label in enumerate(labels, 1)]
            choice = wx.SingleChoiceDialog(self, _("Choose a channel to play:"),
                                           _("Go to Channel Number"), labels)
            try:
                index = choice.GetSelection() if choice.ShowModal() == wx.ID_OK else -1
            finally:
                choice.Destroy()
            if 0 <= index < len(matches):
                self._play_live_channel(matches[index])
            return
        channel = matches[0] if matches else None
        if channel is None and len(digits) <= len(str(len(channels))) and int(digits) <= len(channels):
            at_position = channels[int(digits) - 1]
            if not viewing_tools.number_of(at_position):
                channel = at_position
        if channel is None:
            message_box(_("Channel number {number} was not found.").format(number=digits),
                        _("Go to Channel Number"), wx.OK | wx.ICON_INFORMATION)
            return
        self._play_live_channel(channel)

    _PROGRAM_MATCH_QUALITY_TAGS = ("hd", "sd", "fhd", "uhd", "4k", "hevc", "h264", "h.264")

    @classmethod
    def _program_match_base(cls, name_lower: str) -> str:
        for pat in cls._PROGRAM_MATCH_QUALITY_TAGS:
            name_lower = name_lower.replace(" {pat}".format(pat=pat), "")
            name_lower = name_lower.replace("({pat})".format(pat=pat), "")
            name_lower = name_lower.replace("[{pat}]".format(pat=pat), "")
        return name_lower.strip()

    def _program_match_index(self, channels=None, *, publish=True):
        """Per-channel match features plus a result memo, for the current playlist.

        Highlighting an EPG search row resolves its playlist channel on the GUI
        thread (the recording menu needs it), and normalizing ~50,000 channel
        names per highlight froze the app and NVDA for 2.5 s. The features only
        change when ``all_channels`` is replaced, so they are built once per
        playlist load and keyed on that list's identity.
        """
        if channels is None:
            channels = self.all_channels
        cached = getattr(self, "_program_match_cache", None)
        mapping_version = channel_preferences.version
        if (publish and cached is not None and cached.channels is channels
                and cached.mapping_version == mapping_version):
            return cached
        rows = []
        by_tvg_id: Dict[str, Dict[str, str]] = {}
        by_name: Dict[str, tuple] = {}
        by_tvg_name: Dict[str, tuple] = {}
        by_canon: Dict[str, tuple] = {}
        by_base: Dict[str, tuple] = {}
        tvg_id_rows: List[tuple] = []
        manual_ids = {}
        id_groups = {}
        for position, ch in enumerate(channels):
            mapped = channel_preferences.epg_id(ch)
            if mapped:
                manual_ids.setdefault(mapped.lower(), ch)
                continue
            ch_name = ch.get("name", "")
            ch_tvg_name = ch.get("tvg-name", "")
            ch_tvg_id = (ch.get("tvg-id", "") or "").lower()
            if ch_tvg_id:
                id_groups.setdefault(ch_tvg_id, {}).setdefault(ch_name.casefold(), ch)
            if ch_tvg_id and ch_tvg_id not in by_tvg_id:
                by_tvg_id[ch_tvg_id] = ch
            ch_name_lower = ch_name.lower()
            ch_tvg_lower = ch_tvg_name.lower()
            ch_name_norm = canonicalize_name(strip_noise_words(ch_name))
            ch_base = IPTVClient._program_match_base(ch_name_lower)
            rows.append((
                ch,
                ch_tvg_id,
                ch_name_lower,
                ch_tvg_lower,
                ch_name_norm,
                canonicalize_name(strip_noise_words(ch_tvg_name)) if ch_tvg_name else "",
                ch_base,
            ))
            if ch_tvg_id:
                tvg_id_rows.append((position, ch, ch_tvg_id))
            # The first channel of a name wins, like the scan it replaces.
            by_name.setdefault(ch_name_lower, (position, ch))
            if ch_tvg_lower:
                by_tvg_name.setdefault(ch_tvg_lower, (position, ch))
            if ch_name_norm:
                by_canon.setdefault(ch_name_norm, (position, ch))
            if ch_tvg_name:
                ch_tvg_norm = canonicalize_name(strip_noise_words(ch_tvg_name))
                by_canon.setdefault(ch_tvg_norm, (position, ch))
            if ch_base:
                by_base.setdefault(ch_base, (position, ch))
        memo: Dict[tuple, Optional[Dict[str, str]]] = {}
        by_tvg_id.update(manual_ids)
        index = _ProgramMatchIndex(
            channels=channels,
            rows=rows,
            by_tvg_id=by_tvg_id,
            memo=memo,
            by_name=by_name,
            by_tvg_name=by_tvg_name,
            by_canon=by_canon,
            by_base=by_base,
            tvg_id_rows=tvg_id_rows,
            mapping_version=mapping_version,
            id_collisions={key: list(group.values()) for key, group in id_groups.items() if len(group) > 1},
        )
        if publish:
            self._program_match_cache = index
        return index

    def _warm_program_match_index(self) -> None:
        """Build the match index off the GUI thread.

        It covers every channel in the playlist: on a provider with 257,000
        channels that is seconds of work, and the user must not pay it while
        highlighting a row.
        """
        channels = self.all_channels
        generation = getattr(self, "_program_match_generation", 0)

        def worker():
            try:
                index = IPTVClient._program_match_index(self, channels, publish=False)
                if (self.all_channels is channels
                        and getattr(self, "_program_match_generation", 0) == generation):
                    self._program_match_cache = index
            except Exception:
                LOG.debug("IPTVClient._warm_program_match_index: ignored exception", exc_info=True)

        threading.Thread(target=worker, name="program-match-index", daemon=True).start()

    def _find_matching_channel_for_program(self, program: Dict[str, str]) -> Optional[Dict[str, str]]:
        """Find the playlist channel that best matches an EPG/search program row."""
        channel_name = program.get("channel_name", "")
        channel_id = program.get("channel_id", "")
        if not channel_name and not channel_id:
            return None

        # Through the class: test doubles stand in for the frame here.
        index = IPTVClient._program_match_index(self)
        memo = index.memo
        memo_key = (channel_name, channel_id)
        if memo_key in memo:
            return memo[memo_key]
        channel_id_lower = channel_id.lower() if channel_id else ""
        # An exact tvg-id scores 100, which nothing else reaches, and ties keep
        # the first channel: the same answer the full scan below would give.
        exact = index.by_tvg_id.get(channel_id_lower) if channel_id_lower else None
        from channel_identity import choose_source_collision, xmltv_id
        original_id = xmltv_id(channel_id_lower)
        collisions = (index.id_collisions or {}).get(original_id)
        owners = {ch.get("provider-id") or ch.get("playlist-id") for ch in collisions or []}
        owners.discard(None)
        owners.discard("")
        # Preserve first-id-wins for ordinary aliases in one source. A
        # qualified guide id or distinct known playlist/account owners is
        # evidence of independent namespaces that require a name match.
        if (len(owners) > 1 or original_id != channel_id_lower) and not (exact and channel_preferences.epg_id(exact)):
            choices = collisions or ([index.by_tvg_id[original_id]] if original_id in index.by_tvg_id else [])
            key = choose_source_collision({"name": channel_name}, {str(n): ch.get("name") or ch.get("tvg-name") or ""
                                                                   for n, ch in enumerate(choices)})
            selected = choices[int(key)] if key is not None else None
            memo[memo_key] = selected
            return selected
        if exact is not None:
            memo[memo_key] = exact
            return exact

        matching_channel = None
        best_score = 0
        channel_name_lower = channel_name.lower() if channel_name else ""
        channel_name_norm = canonicalize_name(strip_noise_words(channel_name)) if channel_name else ""
        channel_base = IPTVClient._program_match_base(channel_name_lower)
        words_epg = set(channel_name_norm.split())
        # The numbers in a name are the channel: "BBC 1" and "BBC 2" are
        # different channels. The canonical name drops a standalone digit as a
        # noise word, so without this the guide's "BBC 1" landed on the
        # playlist's "BBC 2".
        programme_numbers = significant_channel_numbers(
            id_number_text(channel_id), channel_name)

        # The strong rules are equality rules, so they are dictionary lookups.
        # The weak ones (a substring, a word in common) score 40 and at most 30,
        # so they cannot beat a strong match - and the scan that used to look
        # for them cost half a second on a 257,000-channel playlist, on the GUI
        # thread, for every row the user highlighted.
        best_index = -1
        for score, table, key in (
            (90, index.by_name, channel_name_lower),
            (90, index.by_tvg_name, channel_name_lower),
            (70, index.by_canon, channel_name_norm),
            (60, index.by_base, channel_base),
        ):
            if not key:
                continue
            hit = table.get(key)
            if hit is None:
                continue
            row_index, channel = hit
            if numbers_disagree(programme_numbers, _channel_numbers(channel)):
                continue
            if score > best_score or (score == best_score and row_index < best_index):
                best_score = score
                best_index = row_index
                matching_channel = channel
        # The tvg-id rule scores 80 and matches when one id contains the other,
        # so it needs the channels that carry an id at all.
        if channel_id_lower and best_score < 90:
            for row_index, channel, ch_tvg_id in index.tvg_id_rows:
                if numbers_disagree(programme_numbers, _channel_numbers(channel)):
                    continue
                if channel_id_lower in ch_tvg_id or ch_tvg_id in channel_id_lower:
                    if 80 > best_score:
                        best_score = 80
                        best_index = row_index
                        matching_channel = channel
                    break
        if matching_channel is not None and best_score >= 60:
            memo[memo_key] = matching_channel
            return matching_channel

        # Nothing matched strongly: the weak rules need every channel.
        for ch, ch_tvg_id, ch_name_lower, ch_tvg_lower, ch_name_norm, ch_tvg_norm, ch_base in index.rows:
            score = 0

            if numbers_disagree(programme_numbers, _channel_numbers(ch)):
                # A different number is a different channel, whatever else the
                # two names have in common.
                continue

            if channel_id_lower and ch_tvg_id:
                if channel_id_lower in ch_tvg_id or ch_tvg_id in channel_id_lower:
                    score = 80
            if ch_name_lower == channel_name_lower:
                score = max(score, 90)
            if ch_tvg_lower and ch_tvg_lower == channel_name_lower:
                score = max(score, 90)

            if channel_name_norm and (ch_name_norm == channel_name_norm or ch_tvg_norm == channel_name_norm):
                score = max(score, 70)

            if channel_base and ch_base and channel_base == ch_base:
                score = max(score, 60)

            if channel_name_lower and (channel_name_lower in ch_name_lower or ch_name_lower in channel_name_lower):
                score = max(score, 40)
            if ch_tvg_lower and channel_name_lower and (
                    channel_name_lower in ch_tvg_lower or ch_tvg_lower in channel_name_lower):
                score = max(score, 40)

            # Word overlap scores at most 30, so it only matters below that;
            # skipping it otherwise keeps a word set per channel out of memory.
            if score < 30 and words_epg and ch_name_norm:
                words_ch = set(ch_name_norm.split())
                overlap = len(words_epg & words_ch)
                if overlap > 0:
                    total = max(len(words_epg), len(words_ch))
                    score = max(score, int(30 * overlap / total))

            if score > best_score:
                best_score = score
                matching_channel = ch

        result = matching_channel if best_score >= 30 else None
        memo[memo_key] = result
        return result

    def _recording_format_label(self, key: str) -> str:
        labels = {
            "provider_mkv": _("Provider quality (copy, MKV)"),
            "provider_mp4": _("MP4 (original video, AAC audio)"),
            "x264_mkv": _("x264 re-encode (MKV)"),
            "x264_mp4": _("x264 re-encode (MP4)"),
            "provider_mka": _("MKA (all audio tracks, original encoding)"),
            "audio_mp3_v0": _("Audio only (MP3 V0)"),
            "audio_flac": _("Audio only (FLAC)"),
            "audio_wav": _("Audio only (WAV)"),
            "audio_aac_m4a": _("Audio only (AAC, M4A)"),
            "audio_opus": _("Audio only (Opus)"),
        }
        return labels.get(key, labels[recorder.DEFAULT_RECORDING_FORMAT])

    def _schedule_window_label(self, job: Dict[str, object]) -> str:
        try:
            start_dt = datetime.datetime.fromtimestamp(float(job.get("start_ts") or 0), datetime.timezone.utc)
            stop_dt = datetime.datetime.fromtimestamp(float(job.get("stop_ts") or 0), datetime.timezone.utc)
            start_local = utc_to_local(start_dt)
            stop_local = utc_to_local(stop_dt)
            return "{start} - {end}".format(
                start=start_local.strftime("%Y-%m-%d %H:%M"),
                end=stop_local.strftime("%Y-%m-%d %H:%M"),
            )
        except Exception:
            return _("Unknown time")

    def _schedule_program_recording(self, channel: Dict[str, str], program: Dict[str, str],
                                    *, repeat: str = ""):
        if not channel:
            message_box(_("Could not identify the channel."), _("Schedule Recording"), wx.OK | wx.ICON_ERROR)
            return
        try:
            # Issue #33: the scheduled job stores the format resolved for the
            # channel's media type, so a radio programme records audio-only.
            fmt, _media, _source = self._recording_format_for_channel(channel)
            job = dvr.build_job(
                channel,
                program,
                fmt,
                pre_padding_minutes=self.config.get("recording_pre_padding_minutes", 0),
                post_padding_minutes=self.config.get("recording_post_padding_minutes", 2),
                repeat=repeat,
            )
        except Exception as err:
            message_box(_("Could not schedule recording:\n{error}").format(error=err),
                          _("Schedule Recording"), wx.OK | wx.ICON_ERROR)
            return

        if float(job.get("stop_ts") or 0) <= time.time():
            message_box(_("This programme has already ended."), _("Schedule Recording"),
                          wx.OK | wx.ICON_INFORMATION)
            return

        from background_tasks import start_operation
        import recording_limits
        scheduler = self._ensure_dvr_scheduler(start=True)
        config = dict(self.config)
        operation = "epg-schedule-" + str(hash((self._channel_record_key(channel), job["start_at"], job["end_at"])))

        def preflight():
            duplicate = self._find_duplicate_scheduled_job(job)
            warning = "" if duplicate else recording_limits.warning(
                config, channel, job["start_ts"], job["stop_ts"], scheduler.list_jobs(include_done=False))
            return duplicate, warning

        def error_message(error):
            message_box(_("Could not schedule recording:\n{error}").format(error=error),
                        _("Schedule Recording"), wx.OK | wx.ICON_ERROR, parent=self)

        def ready(result, error):
            if error:
                error_message(error)
                return
            duplicate, warning = result
            if duplicate and not repeat:
                message_box(_("This programme is already scheduled to record."),
                            _("Schedule Recording"), wx.OK | wx.ICON_INFORMATION, parent=self)
                return
            if warning:
                from recording_conflicts_ui import confirm_conflicts
                if not confirm_conflicts(self, channel, job["start_ts"], job["stop_ts"], warning, proposal=job):
                    return
            def save():
                if duplicate:
                    if not scheduler.set_repeat(str(duplicate["id"]), repeat,
                                                expected_window=(duplicate["start_ts"], duplicate["stop_ts"])):
                        raise ValueError(_("The recording changed. Reopen its timing dialog."))
                else:
                    scheduler.add_job(job, channel_key=self._channel_record_key)
                return True if duplicate else self._epg_guide_is_usable()
            def saved(usable, error):
                if error:
                    error_message(error)
                elif duplicate:
                    message_box(_("Recording updated to repeat."), _("Schedule Recording"),
                                wx.OK | wx.ICON_INFORMATION, parent=self)
                else:
                    self._report_scheduled_program(job, usable)
            start_operation(self, operation + "-write", save, saved, wx.CallAfter)
        start_operation(self, operation, preflight, ready, wx.CallAfter)

    def _report_scheduled_program(self, job, usable):
        if not usable:
            # The guide is not imported (or not current), so this is the only
            # programme the user could see and the schedule can offer no
            # picture of what is coming. Say so: an empty Scheduled Recordings
            # window otherwise looks like the schedule silently failed.
            message_box(
                _("Recording scheduled.\n\nThe programme guide has not been "
                  "imported yet, so the Scheduled Recordings window may not "
                  "list anything, and this may be the only episode you can "
                  "schedule. Import the guide from File > Import EPG to DB to "
                  "see and schedule upcoming programmes."),
                _("Schedule Recording"), wx.OK | wx.ICON_INFORMATION)
            return
        message_box(
            _("Scheduled recording:\n{title}\n{time}").format(
                title=job.get("display_title") or job.get("title") or "",
                time=self._schedule_window_label(job),
            ),
            _("Schedule Recording"), wx.OK | wx.ICON_INFORMATION)

    def _schedule_epg_program_recording(self, program: Dict[str, str], *, repeat: str = ""):
        channel = self._find_matching_channel_for_program(program)
        if not channel:
            message_box(
                _("Could not find channel '{channel}' in your playlist.").format(
                    channel=program.get("channel_name", "")),
                _("Channel Not Found"),
                wx.OK | wx.ICON_WARNING,
            )
            return
        self._schedule_program_recording(channel, program, repeat=repeat)

    def _find_duplicate_scheduled_job(self, new_job: Dict[str, object]) -> Optional[Dict[str, object]]:
        new_channel = new_job.get("channel") if isinstance(new_job.get("channel"), dict) else {}
        new_key = self._channel_record_key(new_channel) if isinstance(new_channel, dict) else ""
        for job in self._ensure_dvr_scheduler().list_jobs(include_done=False):
            channel = job.get("channel") if isinstance(job.get("channel"), dict) else {}
            key = self._channel_record_key(channel) if isinstance(channel, dict) else ""
            if (key and key == new_key
                    and job.get("start_at") == new_job.get("start_at")
                    and job.get("end_at") == new_job.get("end_at")):
                return job
        return None

    def _refresh_series_recordings(self) -> None:
        """Scheduler thread: fill series rules from the current EPG horizon."""
        scheduler = self._ensure_dvr_scheduler()
        rules = [job for job in scheduler.list_jobs()
                 if job.get("repeat") == "series"
                 and job.get("status") != dvr.STATUS_CANCELED]
        if not rules or not epg_database_has_programmes(get_db_path()):
            return
        now = datetime.datetime.now(datetime.timezone.utc)
        db = EPGDatabase(get_db_path(), readonly=True)
        try:
            for rule in rules:
                channel = rule.get("channel") or {}
                title = str(rule.get("title") or "").strip().casefold()
                if not channel or not title:
                    continue
                candidates = []
                for program in db.get_schedule(channel, now, now + datetime.timedelta(days=14)):
                    if dvr.program_title(program).strip().casefold() != title:
                        continue
                    try:
                        pre, post = dvr.series_padding_at(rule, program.get('start') or '')
                        candidates.append(dvr.build_job(channel, program, str(rule.get("format") or "provider_mkv"),
                                                        pre_padding_minutes=pre, post_padding_minutes=post))
                    except (ValueError, TypeError):
                        continue
                scheduler.add_series_episodes(rule, candidates, self._channel_record_key)
        finally:
            db.close()

    def _show_scheduled_recordings(self, *_args):
        if self._dvr_dialog:
            try:
                self._dvr_dialog.refresh()
                self._dvr_dialog.Show()
                self._dvr_dialog.Raise()
                return
            except Exception:
                self._dvr_dialog = None
        self._dvr_dialog = ScheduledRecordingsDialog(self, self._ensure_dvr_scheduler(start=True))
        self._dvr_dialog.Show()

    def _on_dvr_schedule_updated(self):
        if getattr(self, "_closing_application", False):
            return
        manager = getattr(self, "_recording_power", None)
        if manager:
            manager.refresh()
        def refresh():
            if getattr(self, "_closing_application", False):
                return
            dlg = getattr(self, "_dvr_dialog", None)
            if dlg:
                try:
                    dlg.refresh()
                except Exception:
                    LOG.debug("IPTVClient._on_dvr_schedule_updated.refresh: ignored exception", exc_info=True)
            self._report_failed_recordings()
            # A canceled or completed job can be the last thing an armed shutdown
            # was waiting for.
            self._maybe_shutdown_after_recordings()
        wx.CallAfter(refresh)

    def _report_failed_recordings(self):
        """Tell the user when a scheduled recording was lost.

        The job record keeps the reason, but nothing showed it: the dialog
        lists the status, and the recording simply never appeared. A failed or
        missed job is reported once, through the app's modal queue.
        """
        scheduler = getattr(self, "dvr_scheduler", None)
        if scheduler is None:
            return
        reported = getattr(self, "_reported_failed_recordings", None)
        if reported is None:
            reported = set()
            self._reported_failed_recordings = reported
        for job in scheduler.list_jobs(include_done=True):
            status = str(job.get("status") or "")
            if status not in {dvr.STATUS_FAILED, dvr.STATUS_MISSED}:
                continue
            job_id = str(job.get("id") or "")
            if not job_id or job_id in reported:
                continue
            reported.add(job_id)
            title = str(job.get("display_title") or job.get("title") or "")
            status_text = {"failed": _("Failed"), "missed": _("Missed")}.get(status, status)
            message = "{0}: {1}".format(status_text, title) if title else status_text
            reason = str(job.get("message") or "")
            if reason:
                message = message + "\n" + reason
            self._show_or_queue_message_box(message, _("Scheduled Recording"),
                                             wx.OK | wx.ICON_ERROR)

    def _single_stream_provider_busy(self, url: str, *, include_player: bool = True) -> bool:
        """Whether another app-owned media operation holds this provider's slot."""
        key = single_stream_provider_key(url)
        if not key:
            return False
        recorder = getattr(self, "recorder", None)
        if recorder is not None and recorder.has_active_connection(key):
            return True
        buffers = getattr(self, '_live_buffers', None)
        if buffers is not None and buffers.has_provider(key) and not buffers.owns_url(url):
            return True
        if include_player:
            frame = getattr(self, "_internal_player_frame", None)
            if frame is not None and not getattr(frame, "_destroyed", False):
                current = getattr(frame, "_current_url", "") or getattr(frame, "_last_resolved_url", "")
                if single_stream_provider_key(current) == key:
                    stopping = getattr(frame, "_vlc_stop", None)
                    if (not getattr(frame, "_manual_stop", False)
                            or (stopping is not None and not stopping.done())):
                        return True
        caster = getattr(self, "caster", None)
        cast_url = getattr(self, "_active_cast_source_url", "")
        if caster is not None and caster.is_connected() and single_stream_provider_key(cast_url) == key:
            return True
        return False

    def _single_stream_provider_refusal(self) -> str:
        """Use the existing localized one-stream explanation before opening media."""
        return _ffmpeg_exit_reason(-858797304)

    def _single_stream_provider_has_recording(self, url: str) -> bool:
        key = single_stream_provider_key(url)
        recorder = getattr(self, "recorder", None)
        return bool(key and recorder is not None and recorder.has_active_connection(key))

    def _start_scheduled_recording(self, job: Dict[str, object]):
        channel = job.get("channel") if isinstance(job.get("channel"), dict) else {}
        if not channel:
            raise RuntimeError(_("Scheduled recording is missing channel data."))
        url = self._resolve_live_url(channel)
        if not url:
            raise RuntimeError(_("Could not find a stream URL for this channel."))
        if getattr(self, '_live_buffer_pending', False):
            # A scheduler callback must return a Recording or raise. Returning
            # None here would leave the job falsely marked as recording.
            raise RuntimeError(_("The live buffer is switching sources. The scheduled recording could not start."))
        # Issue #33: preempt any advisory classification probe before the
        # busy check, so its connection cannot refuse this recording on a
        # one-stream provider.
        self._terminate_media_probe(channel)
        took_over_at = None
        if RecordingReportsMixin._hand_over_recording(
                self, job, dict(channel, url=url), single_stream_provider_key(url)):
            took_over_at = time.time()
            # The wait can outlive a portal's stream link.
            url = self._resolve_live_url(channel) or url
        if IPTVClient._single_stream_provider_busy(self, url):
            raise RuntimeError(IPTVClient._single_stream_provider_refusal(self))
        # Issue #33: revalidate the stream type at execution time. A job saved
        # while the type was unknown (or under the old single preference) may
        # carry a video preset for what is now known to be an audio-only
        # stream: remap it to the audio preference instead of writing an
        # audio-only MKV/MP4. Other stored choices are left alone, preserving
        # the job's pre-existing behaviour.
        media, _source = self._classify_channel_media(channel)
        fmt, remapped = media_type.remap_format_for_media(
            normalize_recording_format(job.get("format")), media,
            self.config.get("recording_format_audio"),
            self.config.get("recording_format_video"))
        if remapped:
            LOG.warning("Scheduled recording %s: audio-only stream detected; "
                        "remapped video format %s to %s",
                        job.get("id"), job.get("format"), fmt)
        out_dir = get_recordings_dir(self.config)
        headers = channel_http_headers(channel)
        # This runs on the scheduler's own thread, so the stream can be asked
        # here which audio tracks it carries. The player is not consulted from
        # off the UI thread: the channel's remembered track and the audio
        # preferences decide.
        local = getattr(self, '_buffer_probe_input', None)
        probe_url, probe_headers = local(url, headers) if callable(local) else (url, headers)
        choice = self._recording_audio_choice(
            probe_url, probe_headers, self._recording_audio_intent(channel, from_player=False))
        audio_track, audio_count = choice if choice else (None, 0)
        rec = self.recorder.start(
            url,
            str(job.get("display_title") or job.get("title") or self._channel_display_name(channel)),
            fmt,
            headers,
            out_dir,
            key="dvr:{id}".format(id=job.get("id")),
            metadata={"dvr_job_id": job.get("id"), "planned_stop_ts": job.get("stop_ts"),
                      "channel_name": dvr.channel_name(channel), "channel": dict(channel),
                      **({"took_over_at": took_over_at} if took_over_at else {})},
            on_finish=self._on_recording_finished,
            audio_track=audio_track,
            audio_track_count=audio_count,
            connection_key=single_stream_provider_key(url),
        )
        self._note_recording_started()
        # This is a scheduler-thread callback.  It can arrive while the
        # user is still reading the confirmation that created the job, so it
        # must use the notification gate rather than nesting a second modal
        # message box in wxMSW's first message loop.
        message = _("Scheduled recording started:\n{title}").format(
            title=job.get("display_title") or job.get("title") or "")
        wx.CallAfter(RecordingReportsMixin._report_recording_success, self,
                     message, _("Scheduled Recording"), message)
        return rec

    def _stop_scheduled_recording(self, job: Dict[str, object]):
        rec_id = job.get("recording_id")
        if rec_id:
            try:
                if self.recorder.stop(int(rec_id), reason="scheduled"):
                    return
            except Exception:
                LOG.debug("IPTVClient._stop_scheduled_recording: ignored exception", exc_info=True)
        # The recording id did not resolve (the capture is already gone): stop
        # by key, or the job keeps recording past its scheduled end.
        self.recorder.stop_key("dvr:{id}".format(id=job.get("id")), reason="scheduled")

    def _upcoming_dvr_jobs(self) -> List[Dict[str, object]]:
        """Scheduled DVR jobs that would be lost if the app closed now."""
        scheduler = getattr(self, "dvr_scheduler", None)
        if scheduler is None:
            return []
        try:
            jobs = scheduler.list_jobs(include_done=False)
        except Exception:
            LOG.debug("IPTVClient._upcoming_dvr_jobs: ignored exception", exc_info=True)
            return []
        upcoming = {}
        for job in jobs:
            if job.get("status") != dvr.STATUS_SCHEDULED:
                continue
            if dvr.paused_occurrence(job):
                if job.get("repeat") not in dvr.TIME_REPEATS:
                    continue
                last = datetime.date.fromisoformat(job["pause_dates"][1])
                if last > datetime.date.max - datetime.timedelta(days=8):
                    continue
                job = dvr.next_time_occurrence(
                    job, time.time(), future_only=True, earliest_date=last + datetime.timedelta(days=1))
                if dvr.paused_occurrence(job):
                    continue
            upcoming[job["id"]] = job
        return sorted(upcoming.values(), key=lambda job: job["start_ts"])

    def _cancel_scheduled_recording(self, job_id: str) -> bool:
        job = self._ensure_dvr_scheduler().get_job(job_id)
        if not job:
            return False
        canceled = self._ensure_dvr_scheduler(start=True).cancel_job(job_id)
        if canceled:
            # The recording may have finished starting since the first read.
            # Stop by the fresh id/key even when that read was still scheduled.
            current = self._ensure_dvr_scheduler().get_job(job_id) or job
            self._stop_scheduled_recording(current)
        return canceled

    def _record_selected(self, *_args):
        channel = self._selected_channel()
        if not channel:
            message_box(_("Select a channel to record first."), _("Record"),
                          wx.OK | wx.ICON_INFORMATION)
            return
        self._record_channel(channel)

    def _record_channel(self, channel: Dict[str, str]):
        key = self._channel_record_key(channel)
        pending = getattr(self, "_pending_recording_starts", None)
        if pending is None:
            pending = self._pending_recording_starts = {}
            self._recording_start_lanes = {}
            self._recording_player_handoffs = {}
        if key in pending:
            self._stop_recording_for_channel(channel)
            return

        lanes = self._recording_start_lanes
        handoffs = self._recording_player_handoffs
        prior = lanes.get(key)
        if prior is None and self.recorder.is_recording(key):
            self._stop_recording_for_channel(channel)
            return

        request = threading.Event()
        pending[key] = request
        channel = dict(channel)
        name = self._channel_display_name(channel)
        headers = channel_http_headers(channel)
        fmt, media, _source = self._recording_format_for_channel(channel)
        intent = self._recording_audio_intent(channel)
        config = {"recordings_dir": self.config.get("recordings_dir", "")}
        self._sync_internal_player_record_state()

        def canceled():
            return request.is_set() or getattr(self, "_closing_application", False)

        def current():
            return pending.get(key) is request and not canceled()

        def handoff():
            state = handoffs.get(key)
            if state and IPTVClient._recording_handoff_is_current(self, state):
                return state
            handoffs.pop(key, None)
            return None

        early_completion = None
        accepted = False

        def completed(rec, code):
            nonlocal early_completion
            if canceled():
                return
            if accepted:
                # A very short stream can finish before the start is delivered.
                # Keep its file/outcome checks off wx in that case as well.
                threading.Thread(target=self._on_recording_finished, args=(rec, code),
                                 name="Recording completion report", daemon=True).start()
            else:
                early_completion = rec, code

        def finish(rec=None, error=None, settled=None):
            nonlocal accepted
            if not current() and rec is not None:
                # Cancellation may arrive after FFmpeg starts but before the
                # GUI accepts it. Release the slot before a replacement tries.
                def discard():
                    try:
                        self.recorder.stop(rec.id, wait=True)
                    finally:
                        wx.CallAfter(finish, settled=settled)
                threading.Thread(target=discard, name="Canceled recording cleanup", daemon=True).start()
                return

            if settled is not None:
                if lanes.get(key) is settled:
                    lanes.pop(key)
                settled.set_result(None)
            latest = current()
            if latest:
                pending.pop(key)
            if key not in pending and key not in lanes:
                IPTVClient._complete_recording_handoff(self, key, channel, name,
                                                       None if early_completion else rec)
            if not latest:
                if settled is not None and not getattr(self, "_closing_application", False):
                    self._sync_internal_player_record_state()
                    IPTVClient._recording_work_released(self)
                return
            accepted = rec is not None
            self._sync_internal_player_record_state()
            if error is not None:
                IPTVClient._recording_work_released(self)
                self._show_or_queue_message_box(error, _("Recording Error"), wx.OK | wx.ICON_ERROR)
            elif early_completion:
                self._note_recording_started()
                completed(*early_completion)
            elif rec is not None:
                self._announce_live_recording(rec, name, fmt, media)

        def prepare():
            if canceled():
                return
            try:
                url = self._resolve_live_url(channel)
            except ProviderError as err:
                error = _("Provider error: {error}").format(error=err)
            except Exception as err:
                error = _("Could not resolve stream URL:\n{error}").format(error=err)
            else:
                error = None if url else _("Could not find a stream URL for this channel.")
            if not canceled() and not error:
                try:
                    directory = get_recordings_dir(config)
                except Exception as err:
                    error = _("Could not start recording:\n{error}").format(error=err)
            if canceled():
                return
            if error:
                wx.CallAfter(finish, error=error)
            elif prior is None:
                wx.CallAfter(start, url, directory)
            else:
                def resume_preparation(_previous):
                    if not canceled():
                        wx.CallAfter(start, url, directory)
                prior.add_done_callback(resume_preparation)

        def start(url, directory):
            if not current():
                return
            try:
                state = handoff()
                share = state is not None or self._player_is_showing(channel)
                lookup = getattr(self, "_buffer_source", None)
                if callable(lookup) and lookup(url, headers) is not None:
                    share = False
                if IPTVClient._single_stream_provider_busy(self, url, include_player=not share):
                    finish(error=IPTVClient._single_stream_provider_refusal(self))
                    return
                if share and state is None:
                    frame = self._internal_player_frame
                    shown = bool(frame.IsShown())
                    stopped = frame.stop(manual=True)
                    portal = getattr(self, "_portal_playback_worker", None)
                    portal_version = portal.version if portal is not None else None
                    state = handoffs[key] = _RecordingPlayerHandoff(
                        frame, getattr(frame, "_vlc_generation", 0), shown, stopped, url,
                        portal_version, getattr(self, "_continuation_request", 0))
                retiring = IPTVClient._retire_media_probes(self, channel)
            except Exception as err:
                finish(error=_("Could not start recording:\n{error}").format(error=err))
                return
            settled = lanes[key] = concurrent.futures.Future()

            def capture():
                rec = None
                error = None
                try:
                    if retiring is not None:
                        retiring.result()
                    if state is not None:
                        _wait_for_player_stop(state.stopped)
                        catchup_direct.settle_media_session()
                    if not canceled():
                        choice = None
                        if intent:
                            local = getattr(self, "_buffer_probe_input", None)
                            probe_url, probe_headers = local(url, headers) if callable(local) else (url, headers)
                            choice = self._recording_audio_choice(probe_url, probe_headers, intent)
                            if share:
                                catchup_direct.settle_media_session()
                        if not canceled():
                            track, count = choice or (None, 0)
                            rec = self.recorder.start(
                                url, name, fmt, headers, directory, key=key, on_finish=on_finish,
                                metadata={"channel_name": name, "channel": channel},
                                audio_track=track, audio_track_count=count, share_with_player=share,
                                connection_key=single_stream_provider_key(url), canceled=canceled,
                            )
                except Exception as err:
                    if not canceled():
                        LOG.exception("Could not start manual recording")
                        error = _("Could not start recording:\n{error}").format(error=err)
                if canceled() and rec is not None:
                    try:
                        self.recorder.stop(rec.id, wait=True)
                    finally:
                        rec = None
                        wx.CallAfter(finish, rec, error, settled)
                    return
                wx.CallAfter(finish, rec, error, settled)

            def on_finish(rec, code):
                if canceled():
                    if getattr(self, "_shutdown_after_recordings", False):
                        wx.CallAfter(IPTVClient._recording_work_released, self)
                elif accepted:
                    self._on_recording_finished(rec, code)
                else:
                    wx.CallAfter(completed, rec, code)

            try:
                threading.Thread(target=capture, name="Manual recording start", daemon=True).start()
            except RuntimeError as err:
                finish(error=_("Could not start recording:\n{error}").format(error=err), settled=settled)

        try:
            threading.Thread(target=prepare, name="Manual recording preparation", daemon=True).start()
        except RuntimeError as err:
            finish(error=_("Could not start recording:\n{error}").format(error=err))

    def _recording_handoff_is_current(self, state):
        frame = state.frame
        portal = getattr(self, "_portal_playback_worker", None)
        return (not getattr(self, "_closing_application", False)
                and frame is getattr(self, "_internal_player_frame", None)
                and not getattr(frame, "_destroyed", False)
                and state.generation == getattr(frame, "_vlc_generation", 0)
                and getattr(self, "_playback_request", None) is None
                and state.launch_generation == getattr(self, "_continuation_request", 0)
                and state.portal_version == (portal.version if portal is not None else None))

    def _complete_recording_handoff(self, key, channel, name, rec=None):
        state = self._recording_player_handoffs.pop(key, None)
        if not state or not IPTVClient._recording_handoff_is_current(self, state):
            return
        shown, url = state.shown, state.url
        relay = getattr(rec, "relay", None)
        if relay is not None:
            shared = getattr(self, "_shared_recordings", None)
            if shared is None:
                shared = self._shared_recordings = {}
            shared[rec.id] = {"channel": channel, "url": relay.url, "shown": shown}
            url = relay.url
        self._launch_stream(url, name, stream_kind="live", channel=channel,
                            show_internal_player=shown, focus_player=False)

    def _announce_live_recording(self, rec, name, fmt, media):
        self._note_recording_started()
        if media == media_type.MEDIA_AUDIO:
            # The format was resolved from the audio preference: say what the
            # stream is and what is being written, so the automatic choice is
            # announced to screen readers rather than silent.
            started_text = _("Audio-only stream detected. Recording started ({fmt}):\n{path}")
        else:
            started_text = _("Recording started ({fmt}):\n{path}")
        message = started_text.format(fmt=self._recording_format_label(fmt), path=rec.out_path)
        if getattr(self, "config", {}).get("recording_success_notification") in ("speech", "history"):
            RecordingReportsMixin._report_recording_success(self, message, _("Recording"),
                                                           _("Recording") + ": " + name)
        else:
            self._show_or_queue_message_box(message, _("Recording"), wx.OK | wx.ICON_INFORMATION)

    def _player_is_showing(self, channel: Dict[str, str]) -> bool:
        """True while the built-in player is playing this live channel."""
        current = getattr(self, "_internal_player_channel", None)
        frame = getattr(self, "_internal_player_frame", None)
        if (not current or not channel or getattr(frame, "_manual_stop", False)
                or getattr(self, "_internal_player_stream_kind", "live") != "live"
                or not self._internal_player_has_media()):
            return False
        caster = getattr(self, "caster", None)
        if caster is not None and caster.is_connected():
            return False
        return self._channel_record_key(current) == self._channel_record_key(channel)

    def _end_shared_playback(self, shared: Dict[str, object]) -> None:
        """UI thread: the recording the player was watching through has ended.

        Back to the provider directly - once the recording's own connection
        has been released, and only if the player is still on that recording
        (the user may have stopped it or moved on to something else).
        """
        frame = getattr(self, "_internal_player_frame", None)
        if (frame is None or getattr(frame, "_destroyed", False)
                or getattr(frame, "_current_url", None) != shared["url"]
                or getattr(frame, "_manual_stop", False)):
            return
        player_stopped = frame.stop(manual=True)
        generation = getattr(frame, "_vlc_generation", 0)
        portal = getattr(self, "_portal_playback_worker", None)
        state = _RecordingPlayerHandoff(
            frame, generation, shared["shown"], player_stopped, shared["url"],
            portal.version if portal is not None else None, getattr(self, "_continuation_request", 0))
        channel = shared["channel"]

        def ready(url):
            if url and IPTVClient._recording_handoff_is_current(self, state):
                self._launch_stream(url, self._channel_display_name(channel), stream_kind="live",
                                    channel=channel, show_internal_player=shared["shown"],
                                    focus_player=False)

        def resume():
            _wait_for_player_stop(player_stopped)
            catchup_direct.settle_media_session()
            try:
                url = self._resolve_live_url(channel)
            except Exception:
                LOG.debug("Could not resolve live stream after recording", exc_info=True)
            else:
                wx.CallAfter(ready, url)

        threading.Thread(target=resume, daemon=True).start()

    def _recording_audio_intent(self, channel: Dict[str, str], *, from_player: bool = True):
        """How a recording of ``channel`` picks its audio track, or None.

        The built-in player showing this channel is the best witness: the track
        it is playing is the one the user is listening to, audio description
        or not. Otherwise the player's own rules apply - the track remembered
        for the channel, the audio-description preference, then the preferred
        tracks. None when nothing asks for a particular track, which leaves the
        choice to ffmpeg as before. ``from_player`` is False off the UI thread,
        where the player must not be touched.
        """
        key = self._channel_audio_key(channel)
        frame = getattr(self, "_internal_player_frame", None)
        if (from_player and frame is not None and key
                and key == getattr(self, "_internal_player_audio_key", "")
                and self._internal_player_has_media()):
            try:
                tracks = frame._get_audio_tracks()
                if tracks:
                    index = active_audio_track_index(
                        tracks, frame._current_audio_track_id(),
                        getattr(frame, "_wanted_audio_track_name", ""))
                    name = tracks[index][1]
                    described = names_audio_description(name)
                    # libVLC and ffmpeg name tracks differently, so the name
                    # rarely matches; the position does, and a described track
                    # is found by its flag even where the position differs.
                    return {"keywords": (["audio description"] if described else []) + [name],
                            "fallback_index": index, "prefer_ad": described}
            except Exception:
                LOG.debug("IPTVClient._recording_audio_intent: ignored exception", exc_info=True)
        prefer_ad = self._bool_pref(self.config.get("prefer_audio_description", False))
        keywords = ordered_preference_keywords(
            self._remembered_channel_audio_track(key),
            prefer_audio_description=prefer_ad,
            last_manual=self.config.get("last_audio_track") or "",
            preferred=self.config.get("preferred_audio_tracks") or [],
        )
        fallback = self._remembered_channel_audio_track_index(key)
        if not keywords and fallback is None:
            return None
        return {"keywords": keywords, "fallback_index": fallback, "prefer_ad": prefer_ad}

    @staticmethod
    def _recording_audio_choice(url, headers, intent):
        """Worker thread: (track to keep, tracks in the stream), or None.

        None - keep ffmpeg's own pick - when nothing asks for a track, when the
        stream cannot be asked, or when no track matches.
        """
        if not intent:
            return None
        fetch_url, url_headers = split_stream_modifiers(url)
        streams = probe_audio_streams(fetch_url, merge_headers(headers, url_headers))
        if not streams:
            return None
        labels = [audio_stream_label(position, stream) for position, stream in enumerate(streams)]
        index = select_preferred_audio_track(
            list(enumerate(labels)), intent.get("keywords") or [],
            fallback_index=intent.get("fallback_index"),
            prefer_ad=bool(intent.get("prefer_ad")))
        LOG.info("Recording audio tracks %s; keeping %s", labels,
                 "ffmpeg's default" if index is None else labels[index])
        if index is None:
            return None
        return index, len(streams)

    def _stop_recording_for_channel(self, channel: Dict[str, str]):
        key = self._channel_record_key(channel)
        request = getattr(self, "_pending_recording_starts", {}).pop(key, None)
        if request is not None:
            request.set()
            if key not in self._recording_start_lanes:
                IPTVClient._complete_recording_handoff(self, key, channel, self._channel_display_name(channel))
            self._sync_internal_player_record_state()
            IPTVClient._recording_work_released(self)
        if request is not None or self.recorder.stop_key(key):
            message_box(_("Stopping recording for {name}...").format(
                name=self._channel_display_name(channel)),
                _("Recording"), wx.OK | wx.ICON_INFORMATION)
        else:
            message_box(_("This channel is not currently recording."),
                          _("Recording"), wx.OK | wx.ICON_INFORMATION)

    def _stop_selected_recording(self, *_args):
        channel = self._selected_channel()
        if channel:
            key = self._channel_record_key(channel)
            if key in getattr(self, "_pending_recording_starts", {}) or self.recorder.is_recording(key):
                self._stop_recording_for_channel(channel)
                return
        # Fall back: if exactly one recording is active, stop it.
        active = self.recorder.list_active()
        if len(active) == 1:
            self.recorder.stop(active[0].id)
            message_box(_("Stopping recording..."), _("Recording"), wx.OK | wx.ICON_INFORMATION)
        elif not active:
            message_box(_("No recordings are currently active."),
                          _("Recording"), wx.OK | wx.ICON_INFORMATION)
        else:
            self._stop_all_recordings()

    def _stop_all_recordings(self, *_args):
        pending = getattr(self, "_pending_recording_starts", {})
        count = len(pending)
        channel = getattr(self, "_internal_player_channel", None)
        for key, request in pending.items():
            request.set()
            if channel and key not in self._recording_start_lanes and key == self._channel_record_key(channel):
                IPTVClient._complete_recording_handoff(self, key, channel, self._channel_display_name(channel))
        pending.clear()
        self._sync_internal_player_record_state()
        count += self.recorder.stop_all()
        IPTVClient._recording_work_released(self)
        if count:
            message_box(_("Stopping {count} recording(s)...").format(count=count),
                          _("Recording"), wx.OK | wx.ICON_INFORMATION)
        else:
            message_box(_("No recordings are currently active."),
                          _("Recording"), wx.OK | wx.ICON_INFORMATION)

    # ------------------------------------------------------------------ #
    # Shut down the computer when recording is finished                  #
    # ------------------------------------------------------------------ #
    def _set_shutdown_after_recordings(self, enabled: bool) -> bool:
        if not enabled:
            self._shutdown_after_recordings = False
        self.config["shutdown_after_recordings"] = bool(enabled)
        try:
            saved = bool(save_config(self.config))
        except OSError:
            LOG.exception("Could not save the recording shutdown setting")
            saved = False
        self._shutdown_after_recordings = bool(enabled) and saved
        self.config["shutdown_after_recordings"] = self._shutdown_after_recordings
        item = getattr(self, "_shutdown_after_item", None)
        if item is not None:
            try:
                item.Check(self._shutdown_after_recordings)
            except Exception:
                LOG.debug("IPTVClient._set_shutdown_after_recordings: ignored exception", exc_info=True)
        if self._shutdown_after_recordings:
            # Adopt active and queued work; an idle machine waits for the next recording.
            self._recorded_since_shutdown_armed = any(IPTVClient._shutdown_recording_work(self))
        else:
            self._recorded_since_shutdown_armed = False
            if getattr(self, "_shutdown_dialog", None) is not None:
                self._destroy_shutdown_dialog()
        if not saved:
            message_box(
                _("The settings could not be saved. Check the free space and write permissions, then try again."),
                _("Shut Down After Recordings"), wx.OK | wx.ICON_ERROR)
        return saved

    def _on_toggle_shutdown_after_recordings(self, event):
        item = getattr(self, "_shutdown_after_item", None)
        if platform.system() == "Linux":
            # The Linux menu is a popup that is rebuilt on every open, and its check
            # item has no dependable state by the time this runs -- the same reason
            # on_toggle_min_to_tray branches on the platform instead of reading it.
            wanted = not self._shutdown_after_recordings
        else:
            try:
                wanted = bool(item.IsChecked()) if item is not None else not self._shutdown_after_recordings
            except Exception:
                LOG.debug("IPTVClient._on_toggle_shutdown_after_recordings: ignored exception", exc_info=True)
                wanted = not self._shutdown_after_recordings
        if wanted:
            answer = message_box(
                _("The computer will shut down once every recording that is running "
                  "or still scheduled has finished.\n\n"
                  "You get a countdown you can cancel first, and this setting turns "
                  "itself off again as soon as it has been used.\n\n"
                  "Shut down the computer when recordings finish?"),
                _("Shut Down After Recordings"), wx.YES_NO | wx.ICON_QUESTION)
            if answer != wx.YES:
                if item is not None:
                    try:
                        item.Check(False)
                    except Exception:
                        LOG.debug("IPTVClient._on_toggle_shutdown_after_recordings: ignored exception",
                                  exc_info=True)
                return
        self._set_shutdown_after_recordings(wanted)

    def _note_recording_started(self):
        """Record that there is now something for an armed shutdown to wait for."""
        manager = getattr(self, "_recording_power", None)
        if manager:
            manager.refresh()
        if self._shutdown_after_recordings:
            self._recorded_since_shutdown_armed = True
            if getattr(self, "_shutdown_dialog", None) is not None:
                wx.CallAfter(self._maybe_shutdown_after_recordings)

    def _shutdown_recording_work(self):
        scheduler = getattr(self, "dvr_scheduler", None)
        jobs = scheduler.list_jobs(include_done=False) if scheduler is not None else []
        preparing = any(getattr(self, name, None) for name in (
            "_pending_recording_starts", "_recording_start_lanes",
            "_pending_catchup_probes", "_pending_catchup_starts",
            "_catchup_retry_state", "_catchup_downloads",
        )) or any(name.startswith("catchup-address:") for name in getattr(self, "_background_operations", ()))
        return self.recorder.has_unsettled_recordings(), power.pending_job_count(jobs) + int(preparing)

    def _shutdown_ready_after_recordings(self):
        if not self._shutdown_after_recordings or getattr(self, "_suppress_recording_notifications", False):
            return False
        active, pending = IPTVClient._shutdown_recording_work(self)
        return power.should_shutdown(armed=True, recorded_something=self._recorded_since_shutdown_armed,
                                     active_recordings=active, pending_jobs=pending)

    def _maybe_shutdown_after_recordings(self):
        """Start the shutdown countdown if nothing is recording or queued."""
        ready = IPTVClient._shutdown_ready_after_recordings(self)
        if self._shutdown_dialog is not None:
            if not ready:
                self._destroy_shutdown_dialog()
        elif ready:
            self._begin_shutdown_countdown()

    def _recording_work_released(self):
        if getattr(self, "_shutdown_after_recordings", False):
            self._maybe_shutdown_after_recordings()

    def _begin_shutdown_countdown(self):
        LOG.info("Recordings finished; starting the shutdown countdown")
        # No parent: the main window may well be minimized to the tray at this
        # point, and a dialog owned by a hidden window never appears.
        self._shutdown_dialog = ShutdownCountdownDialog(
            None,
            on_cancel=self._cancel_pending_shutdown,
            on_shutdown=self._shutdown_computer_now,
        )
        self._shutdown_dialog.Show()
        self._shutdown_dialog.Raise()

    def _destroy_shutdown_dialog(self):
        dlg, self._shutdown_dialog = self._shutdown_dialog, None
        if dlg is None:
            return
        try:
            dlg.Destroy()
        except Exception:
            LOG.debug("IPTVClient._destroy_shutdown_dialog: ignored exception", exc_info=True)

    def _cancel_pending_shutdown(self):
        self._destroy_shutdown_dialog()
        # The option goes off with the cancel: leaving it armed would spring the
        # same countdown on the user again at the end of the next recording.
        if not self._set_shutdown_after_recordings(False):
            return
        message_box(
            _("Shutdown canceled. Automatic shutdown after recordings is now off."),
            _("Shut Down After Recordings"), wx.OK | wx.ICON_INFORMATION)

    def _shutdown_computer_now(self):
        if self._shutdown_dialog is None:
            return
        self._destroy_shutdown_dialog()
        if not IPTVClient._shutdown_ready_after_recordings(self):
            return
        if not self._set_shutdown_after_recordings(False):
            return
        # Saving the one-shot setting can take time while the recorder and
        # scheduler continue to run. Check again before asking the OS to stop.
        if any(IPTVClient._shutdown_recording_work(self)):
            if self._set_shutdown_after_recordings(True):
                self._recorded_since_shutdown_armed = True
            return
        try:
            power.shutdown_computer()
        except Exception as err:
            message_box(
                _("Could not shut down the computer:\n{error}").format(error=err),
                _("Shut Down After Recordings"), wx.OK | wx.ICON_ERROR)
            return
        # Close through our own handler so the tray icon, scheduler and any
        # finalizing ffmpeg are dealt with properly rather than being cut off.
        self._exit_forced = True
        wx.CallAfter(self.Close, True)

    def _release_recordings_on_exit(self):
        """Let the recorder finish its callbacks before destroying wx objects."""
        self._suppress_recording_notifications = True
        scheduler = getattr(self, 'dvr_scheduler', None)
        if scheduler is not None:
            scheduler.stop()

        def finish():
            if scheduler is not None:
                scheduler.stop(wait=True, timeout=None)
            wx.CallAfter(self._finish_application_exit)

        if self.recorder.begin_shutdown(finish):
            try:
                self._show_playing_info(_("Finishing recordings before exit…"))
            except RuntimeError:
                LOG.debug("The shutdown status window is no longer available", exc_info=True)
            return True
        if scheduler is not None:
            threading.Thread(target=finish, daemon=True, name='DVR shutdown').start()
            return True
        return False

    # -------------------------------------------------------------- #
    # Modal-box-safe notifications                                    #
    #                                                                #
    # Recording finish callbacks fire from the recorder's watcher
    # thread via wx.CallAfter, so they can land while the user is
    # still reading the "Stopping recording..." box. A second
    # wx.MessageBox opened inside a modal box's message loop
    # desynchronizes wxMSW's parent-enable bookkeeping and leaves the
    # main frame permanently disabled ("unavailable" to NVDA, dead to
    # Alt+F4 and Escape). So: never open a notification box while a
    # modal box is up - queue it and show it once the modal closes.
    # -------------------------------------------------------------- #
    _DEFERRED_NOTIFICATION_LIMIT = 8

    def _deferred_notifications(self) -> List[Tuple[str, str, int, Optional[wx.Window], Optional[Callable[[], None]]]]:
        # Must return the *stored* list, not a fresh default: callers append
        # to the return value, so a new default each call would drop entries.
        queue = getattr(self, "_deferred_notification_queue", None)
        if queue is None:
            queue = []
            self._deferred_notification_queue = queue
        return queue

    def _modal_box_is_open(self) -> bool:
        """True while any wx message box is showing in this app."""
        return bool(getattr(self, "_modal_box_depth", 0)) or modal_box_is_open()

    def _show_or_queue_message_box(self, message: str, caption: str, style: int,
                                   *, parent=None, on_dismiss=None) -> None:
        """Show a wx.MessageBox now, or queue it while a modal box is open."""
        if not style & wx.YES_NO:
            import named_bookmarks
            self._notification_history = named_bookmarks.notification(
                getattr(self, "_notification_history", []), caption, message)
        if self._modal_box_is_open():
            queue = self._deferred_notifications()
            if len(queue) < self._DEFERRED_NOTIFICATION_LIMIT:
                queue.append((message, caption, style, parent, on_dismiss))
            else:
                LOG.warning("Dropping deferred notification %r: queue full", caption)
            return
        self._show_message_box(message, caption, style, parent=parent, on_dismiss=on_dismiss)

    def _show_message_box(self, message: str, caption: str, style: int,
                          *, parent=None, on_dismiss=None) -> None:
        """Open a wx.MessageBox, tracking the modal depth it creates."""
        depth = getattr(self, "_modal_box_depth", 0)
        self._modal_box_depth = depth + 1
        try:
            owner = _message_box_owner(parent, getattr(self, "frame", None))
            message_box(message, caption, style, parent=owner)
        except Exception:
            # A notification that cannot be shown must not take the app down
            # with it: the caller is usually a GUI callback.
            LOG.exception("Message box %r could not be shown", caption)
        finally:
            self._modal_box_depth = depth
            if on_dismiss is not None:
                try:
                    on_dismiss()
                except Exception:
                    LOG.exception("Message box dismissal handler failed")
            if depth == 0 and getattr(self, "_deferred_notification_queue", None):
                wx.CallAfter(self._drain_deferred_notifications)








    def _set_recording_format(self, key: str, channel=None):
        # The choice lands on the preference for the kind of channel it was
        # made on: MP3 picked on a TV channel records TV soundtracks as MP3.
        # Saving it as the radio preference instead left TV recordings in MKV.
        key = normalize_recording_format(key)
        media = media_type.MEDIA_UNKNOWN
        if channel:
            media, _source = self._classify_channel_media(channel)
        if media == media_type.MEDIA_AUDIO:
            self.config["recording_format_audio"] = key
        else:
            self.config["recording_format_video"] = key
        save_config(self.config)

    # -- media-type detection (issue #33) ------------------------------------

    def _classify_channel_media(self, channel: Dict[str, str]):
        """``(media, source)`` for a channel: metadata, then the probe cache.

        Never probes here: this runs on the UI thread and in tests. Probing
        is scheduled separately (see ``_schedule_media_probe``).
        """
        media = media_type.channel_media_from_metadata(channel)
        if media:
            return media, media_type.SOURCE_METADATA
        identity = self._channel_record_key(channel)
        cached = self._media_type_cache.lookup(identity, channel.get("url", ""))
        if cached:
            return cached
        return media_type.MEDIA_UNKNOWN, media_type.MEDIA_UNKNOWN

    def _recording_format_for_channel(self, channel: Dict[str, str]):
        """``(format key, media, source)`` honoring per-media-type preferences.

        Every recording entry point resolves through here so manual, player,
        scheduled and catch-up recordings classify the stream the same way.
        """
        media, source = self._classify_channel_media(channel)
        fmt = media_type.resolve_recording_format(
            media,
            self.config.get("recording_format_audio"),
            self.config.get("recording_format_video"),
        )
        if media != media_type.MEDIA_UNKNOWN:
            LOG.info("Resolved recording format %s for %s (media %s via %s)",
                     fmt, self._channel_display_name(channel), media, source)
        return fmt, media, source

    def _open_recordings_folder(self, *_args):
        from background_tasks import start_operation

        config = {"recordings_dir": self.config.get("recordings_dir", "")}

        def open_folder():
            path = get_recordings_dir(config)
            if getattr(self, "_closing_application", False):
                return
            if platform.system() == "Windows":
                os.startfile(path)  # type: ignore[attr-defined]
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])

        def completed(_result, error):
            if error is not None and not getattr(self, "_closing_application", False):
                message_box(_("Could not open folder:\n{error}").format(error=error),
                            _("Recordings"), wx.OK | wx.ICON_ERROR)

        start_operation(self, "open-recordings-folder", open_folder, completed, wx.CallAfter)

    def _open_logs_folder(self, *_args):
        path = get_logs_dir()
        try:
            if platform.system() == "Windows":
                os.startfile(path)  # type: ignore[attr-defined]
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as err:
            message_box(_("Could not open folder:\n{error}").format(error=err),
                          _("Logs"), wx.OK | wx.ICON_ERROR)

    @staticmethod
    def _read_diagnostic_log_tail(path: str, max_bytes: int = 131072) -> str:
        """Read a bounded tail so copying diagnostics cannot freeze the UI."""
        try:
            with open(path, "rb") as handle:
                handle.seek(0, os.SEEK_END)
                size = handle.tell()
                handle.seek(max(0, size - max_bytes))
                return handle.read().decode("utf-8", errors="replace")
        except OSError:
            return ""

    def _copy_diagnostic_information(self, *_args):
        """Copy useful, privacy-safe diagnostics that can be sent to the developer."""
        from app_meta import APP_DISPLAY_NAME, APP_VERSION
        from diagnostic_privacy import sharing_excerpt

        log_path = get_epg_log_path()
        lines = [
            "{name} {version}".format(name=APP_DISPLAY_NAME, version=APP_VERSION),
            _("Platform: {platform}").format(platform=sys.platform),
            _("Python: {version}").format(version=sys.version.split()[0]),
            _("wxPython: {version}").format(version=wx.version()),
            _("EPG enabled: {enabled}").format(enabled=bool(self.config.get("epg_enabled", True))),
            _("Configured playlists: {count}").format(count=len(self.config.get("playlists", []))),
            _("Active recordings: {count}").format(count=len(self.recorder.list_active())),
            "",
            _("EPG debug log (latest 128 KiB):"),
        ]
        tail = self._read_diagnostic_log_tail(log_path)
        lines.append(sharing_excerpt(tail) if tail else _("(No EPG debug log has been written yet.)"))
        report = "\n".join(lines)
        try:
            if not wx.TheClipboard.Open():
                raise RuntimeError(_("The clipboard is unavailable."))
            try:
                wx.TheClipboard.SetData(wx.TextDataObject(report))
            finally:
                wx.TheClipboard.Close()
        except Exception as err:
            message_box(_("Could not copy diagnostic information:\n{error}").format(error=err),
                          _("Diagnostic Information"), wx.OK | wx.ICON_ERROR)
            return
        message_box(_("Diagnostic information was copied to the clipboard. You can paste it into a message to the developer."),
                      _("Diagnostic Information"), wx.OK | wx.ICON_INFORMATION)

    def _choose_recordings_folder(self, *_args):
        # A native dialog may synchronously open its explicit initial path.
        # Let the OS choose the starting folder so an offline share can be replaced.
        dlg = wx.DirDialog(self, _("Set download folder"))
        try:
            if dlg.ShowModal() == wx.ID_OK:
                self.config["recordings_dir"] = dlg.GetPath()
                save_config(self.config)
        finally:
            dlg.Destroy()

    def _build_recording_format_menu(self, channel=None) -> wx.Menu:
        """A submenu of radio items for each recording preset (checked = active).

        The list follows the selected channel's media type (issue #33): an
        audio-only stream offers the audio presets only, so a radio recording
        can never silently land in an MKV/MP4 video container. Rebuilt every
        time the parent Recordings menu opens (see ``_populate_recordings_menu``),
        before keyboard focus can enter the submenu.
        """
        fmt_menu = wx.Menu()
        self._fill_recording_format_menu(fmt_menu, channel)
        return fmt_menu

    def _fill_recording_format_menu(self, fmt_menu: wx.Menu, channel=None) -> None:
        """(Re)build the Recording Format submenu for the selected channel."""
        fmt_menu.Unbind(wx.EVT_MENU)
        while fmt_menu.GetMenuItemCount():
            fmt_menu.DestroyItem(fmt_menu.FindItemByPosition(0))
        if channel is None:
            try:
                channel = self._selected_channel()
            except Exception:
                channel = None
        if channel:
            media, _source = self._classify_channel_media(channel)
            current, _m, _s = self._recording_format_for_channel(channel)
        else:
            media = media_type.MEDIA_UNKNOWN
            current = normalize_recording_format(self.config.get("recording_format_video"))
        for key in media_type.formats_for_media(media):
            item = fmt_menu.AppendRadioItem(wx.ID_ANY, self._recording_format_label(key))
            if key == current:
                item.Check(True)
            fmt_menu.Bind(wx.EVT_MENU, lambda evt, k=key, c=channel: self._set_recording_format(k, c), item)
        if (media == media_type.MEDIA_UNKNOWN and channel is not None
                and self._media_probe_active(channel)):
            # The probe is still classifying this channel: say so with a
            # disabled entry rather than guessing, and keep the UI responsive.
            # Screen readers announce the dimmed item when it is arrowed over.
            status_item = fmt_menu.Append(wx.ID_ANY, _("Checking stream type…"))
            status_item.Enable(False)

    def _media_probe_active(self, channel) -> bool:
        """Whether a classification probe is in flight for this channel."""
        try:
            return self._channel_record_key(channel) in self._media_probe_inflight
        except Exception:
            return False

    def _schedule_media_probe(self, channel) -> None:
        """Kick off a debounced media-type probe for the highlighted channel.

        Arrowing through the channel list must not open a stream per row: the
        probe only starts once the selection has settled for a moment, and it
        always runs off the GUI thread.
        """
        if not channel:
            return
        self._media_probe_token += 1
        token = self._media_probe_token
        wx.CallLater(1500, self._on_media_probe_timer, token, dict(channel))

    def _on_media_probe_timer(self, token: int, channel) -> None:
        if token != self._media_probe_token:
            return  # the selection moved on; this probe is stale
        self._probe_channel_media_now(channel)

    def _probe_channel_media_now(self, channel) -> None:
        """Start a worker-thread probe unless the type is known or in flight."""
        if (not channel or getattr(self, "_closing_application", False)
                or getattr(self, "_pending_recording_starts", None)
                or getattr(self, "_playback_request", None) is not None):
            return
        retiring = getattr(self, "_retiring_media_probes", None)
        if retiring is not None and not retiring.done():
            return
        buffers = getattr(self, '_live_buffers', None)
        if getattr(self, '_live_buffer_pending', False) or (buffers is not None and buffers.owns_url(channel.get('url', ''))):
            return
        media, _source = self._classify_channel_media(channel)
        if media != media_type.MEDIA_UNKNOWN:
            return
        try:
            identity = self._channel_record_key(channel)
        except Exception:
            return
        if identity in self._media_probe_inflight:
            return
        url = channel.get("url") or ""
        try:
            fetch_url, url_headers = split_stream_modifiers(url)
        except Exception:
            return
        if not fetch_url.lower().startswith(("http://", "https://")):
            return
        if self._internal_player_has_media():
            # Something is playing: a probe would be a second connection to a
            # provider that may allow only two (Dispatcharr/SceneTime), so
            # browsing the list while watching would make the next tune fail.
            return
        if IPTVClient._single_stream_provider_busy(self, fetch_url):
            # The provider's one media connection is in use; probing would
            # steal it. The channel stays unclassified (existing behaviour).
            return
        attempt = concurrent.futures.Future()
        with self._media_probe_lock:
            self._media_probe_inflight[identity] = attempt
        LOG.info("Probing media type for %s", self._channel_display_name(channel))
        try:
            threading.Thread(
                target=self._probe_channel_media_worker,
                args=(dict(channel), identity, fetch_url, url_headers, attempt),
                daemon=True,
            ).start()
        except RuntimeError:
            with self._media_probe_lock:
                if self._media_probe_inflight.get(identity) is attempt:
                    del self._media_probe_inflight[identity]
            LOG.exception("Could not start media-type probe")

    def _probe_channel_media_worker(self, channel, identity, url, url_headers, attempt) -> None:
        """Worker thread: classify one stream, then cache the result."""
        from recorder import probe_media_type
        headers = channel_http_headers(channel)
        media = media_type.MEDIA_UNKNOWN

        def _register(proc):
            # A retired attempt passes the handle to the retirement worker
            # without republishing it as an active probe.
            proc.probe_url = url
            with self._media_probe_lock:
                if self._media_probe_inflight.get(identity) is attempt:
                    self._media_probe_procs[identity] = proc
            attempt.set_result(proc)

        try:
            # Re-check the slot immediately before opening the stream, and
            # bail if a user-initiated session preempted this probe while it
            # queued: the probe must never steal a one-stream provider's slot.
            if (not getattr(self, "_closing_application", False)
                    and not getattr(self, '_live_buffer_pending', False)
                    and not (getattr(self, '_live_buffers', None) is not None and self._live_buffers.owns_url(url))
                    and not self._internal_player_has_media()
                    and not IPTVClient._single_stream_provider_busy(self, url)):
                with self._media_probe_lock:
                    launch = attempt.set_running_or_notify_cancel()
                if launch:
                    media = probe_media_type(url, merge_headers(headers, url_headers),
                                             on_popen=_register)
        except Exception:
            LOG.debug("IPTVClient._probe_channel_media_worker: ignored exception",
                      exc_info=True)
        finally:
            with self._media_probe_lock:
                owned = self._media_probe_inflight.get(identity) is attempt
                if not attempt.done():
                    attempt.set_result(None)
                if owned:
                    del self._media_probe_inflight[identity]
                    if self._media_probe_procs.pop(identity, None) is not None:
                        catchup_direct.note_media_released(url)
                    if media != media_type.MEDIA_UNKNOWN:
                        self._media_type_cache.store(identity, channel.get("url", ""),
                                                     media, media_type.SOURCE_PROBE)
        if not owned:
            return
        name = self._channel_display_name(channel)
        if media != media_type.MEDIA_UNKNOWN:
            LOG.info("Media-type probe: %s is an %s stream", name,
                     "audio-only" if media == media_type.MEDIA_AUDIO else "video")
        else:
            # Not cached: moving off and back retries the probe, and the
            # channel keeps today's behaviour (the video preference) rather
            # than being silently misclassified.
            LOG.info("Media-type probe could not classify %s", name)

    def _terminate_media_probe(self, channel) -> None:
        """Kill every in-flight classification probe.

        A user-initiated media session (playback, recording, download)
        preempts the background probe: the probe is only advisory, and on a
        one-stream provider its open connection would otherwise refuse the
        real session's connection.
        """
        # Every probe goes, not only this channel's: another channel's probe
        # may hold a connection on the same provider the session needs.
        barrier = IPTVClient._retire_media_probes(self, channel)
        if barrier is not None:
            barrier.result()

    def _retire_media_probes(self, channel):
        """Share probe retirement across playback and recording requests."""
        lock = getattr(self, "_media_probe_lock", None)
        if lock is None:
            # Callers with no probe state have nothing to retire.
            previous = getattr(self, "_retiring_media_probes", None)
            return previous if previous is not None and not previous.done() else None

        with lock:
            # Between starting and registering FFmpeg, keep its future so the
            # retirement worker waits for the handle before releasing the slot.
            procs, self._media_probe_procs = self._media_probe_procs, {}
            pending = tuple(attempt for identity, attempt in self._media_probe_inflight.items()
                            if not attempt.cancel() and identity not in procs)
            self._media_probe_inflight.clear()
            probes = (*procs.values(), *pending)
            previous = getattr(self, "_retiring_media_probes", None)
            if previous is not None and previous.done():
                previous = None
            if not probes:
                return previous
            retiring = self._retiring_media_probes = concurrent.futures.Future()

            def release():
                try:
                    try:
                        if previous is not None:
                            previous.result()
                    finally:
                        IPTVClient._stop_media_probes(self, channel, probes)
                except Exception as error:
                    retiring.set_exception(error)
                else:
                    retiring.set_result(None)

            try:
                threading.Thread(target=release, name="Media probe release", daemon=True).start()
            except RuntimeError:
                # Keep the detached handles for the next attempt.
                self._retiring_media_probes = previous
                self._media_probe_procs.update((object(), probe) for probe in probes)
                raise
        return retiring

    def _stop_media_probes(self, channel, procs):
        for proc in procs:
            if isinstance(proc, concurrent.futures.Future):
                proc = proc.result()
            if proc is None:
                continue
            if proc.poll() is None:
                LOG.info("Preempting media-type probe for %s", self._channel_display_name(channel))
                try:
                    proc.kill()
                    proc.wait(timeout=5)
                except Exception:
                    LOG.debug("_terminate_media_probe: ignored exception", exc_info=True)
            # Recorded here, not only in the worker: the session that preempted
            # the probe opens its stream before the worker thread gets to run.
            catchup_direct.note_media_released(getattr(proc, "probe_url", ""))

    def _show_recording_padding_dialog(self, _event=None):
        """Let the user set the lead-in/lead-out used for scheduled programmes."""
        dlg = RecordingPaddingDialog(
            self,
            before_minutes=self.config.get("recording_pre_padding_minutes", 0),
            after_minutes=self.config.get("recording_post_padding_minutes", 2),
        )
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            before, after = dlg.get_padding()
            self.config["recording_pre_padding_minutes"] = before
            self.config["recording_post_padding_minutes"] = after
            # save_config normalizes the values as well, protecting against an
            # edited config or a future caller bypassing this dialog.
            save_config(self.config)
        finally:
            dlg.Destroy()

    def _latest_recording_log(self) -> str:
        logs_dir = os.path.join(
            get_recordings_dir(self.config), recorder.RECORDING_LOG_DIRNAME)
        try:
            with os.scandir(logs_dir) as entries:
                logs = [entry for entry in entries
                        if entry.is_file() and entry.name.lower().endswith(".log")]
            return max(logs, key=lambda entry: entry.stat().st_mtime).path if logs else ""
        except OSError:
            return ""

    def _show_recording_problem_times(self, _event=None) -> None:
        from background_tasks import start_operation
        def read():
            log_path = self._latest_recording_log()
            return os.path.splitext(os.path.basename(log_path))[0], recorder.recording_problem_times(log_path)
        def done(result, error):
            if error:
                message_box(str(error), _("Recording Problem Times"), wx.OK | wx.ICON_ERROR, parent=self)
            else:
                self._present_recording_problems(result[0], result[1])
        start_operation(self, "latest-recording-problems", read, done, wx.CallAfter)

    def _choose_recording_position(self, parent, title, problems):
        from modal_guard import show_modal
        dialog = RecordingProblemTimesDialog(parent, title, problems, seek=True)
        try:
            return dialog.position_ms if show_modal(dialog) == wx.ID_OK else None
        finally:
            dialog.Destroy()

    def _present_recording_problems(self, title, problems):
        dlg = RecordingProblemTimesDialog(
            self,
            title=title or _("Recordings"),
            problems=problems,
        )
        try:
            dlg.ShowModal()
        finally:
            dlg.Destroy()

    def _populate_recordings_menu(self, menu: wx.Menu):
        """Fill a Recordings menu (shared by the menubar and the Linux button menu)."""
        start_item = menu.Append(wx.ID_ANY, self._shortcut_label(_("Start Recording"), "record"))
        menu.Bind(wx.EVT_MENU, self._record_selected, start_item)
        stop_item = menu.Append(wx.ID_ANY, _("Stop Recording"))
        menu.Bind(wx.EVT_MENU, self._stop_selected_recording, stop_item)
        stop_all_item = menu.Append(wx.ID_ANY, _("Stop All Recordings"))
        menu.Bind(wx.EVT_MENU, self._stop_all_recordings, stop_all_item)
        menu.AppendSeparator()
        reminders_item = menu.Append(wx.ID_ANY, _("Programme Reminders..."))
        menu.Bind(wx.EVT_MENU, self._show_reminders, reminders_item)
        storage_item = menu.Append(wx.ID_ANY, _("Check Recording Storage..."))
        menu.Bind(wx.EVT_MENU, self._show_recording_storage, storage_item)
        monitor_item = menu.Append(wx.ID_ANY, _("Recording Space Monitor..."))
        menu.Bind(wx.EVT_MENU, self._configure_space_monitor, monitor_item)
        notice = menu.Append(wx.ID_ANY, _("Recording Notifications..."))
        menu.Bind(wx.EVT_MENU, self._configure_recording_notices, notice)
        library_item = menu.Append(wx.ID_ANY, _("Recording Library..."))
        menu.Bind(wx.EVT_MENU, self._show_recording_library, library_item)
        import recording_limits_ui
        limits_item = menu.Append(wx.ID_ANY, _("Recording Connection Limits..."))
        menu.Bind(wx.EVT_MENU, lambda event: recording_limits_ui.show_limits(self), limits_item)
        reserve_item = menu.Append(wx.ID_ANY, _("Minimum Free Space..."))
        menu.Bind(wx.EVT_MENU, self._set_recording_reserve, reserve_item)
        manual_item = menu.Append(wx.ID_ANY, _("Schedule by Time..."))
        menu.Bind(wx.EVT_MENU, self._schedule_by_time, manual_item)
        schedule_item = menu.Append(wx.ID_ANY, _("Scheduled Recordings..."))
        menu.Bind(wx.EVT_MENU, self._show_scheduled_recordings, schedule_item)
        menu.AppendSeparator()
        format_menu = self._build_recording_format_menu()
        menu.AppendSubMenu(format_menu, _("Recording Format"))
        # Rebuild the format choices every time the Recordings menu opens, so
        # the submenu always reflects the selected channel's media type before
        # keyboard focus can enter it.
        menu.Bind(wx.EVT_MENU_OPEN,
                  lambda _evt: self._fill_recording_format_menu(format_menu))
        padding_item = menu.Append(wx.ID_ANY, _("Schedule Padding..."))
        menu.Bind(wx.EVT_MENU, self._show_recording_padding_dialog, padding_item)
        menu.AppendSeparator()
        times_item = menu.Append(
            wx.ID_ANY, _("Recording Problem Times") + "...")
        menu.Bind(wx.EVT_MENU, self._show_recording_problem_times, times_item)
        open_item = menu.Append(wx.ID_ANY, _("Open Recordings Folder"))
        menu.Bind(wx.EVT_MENU, self._open_recordings_folder, open_item)
        folder_item = menu.Append(wx.ID_ANY, _("Set Download Folder..."))
        menu.Bind(wx.EVT_MENU, self._choose_recordings_folder, folder_item)
        menu.AppendSeparator()
        self._shutdown_after_item = menu.AppendCheckItem(
            wx.ID_ANY, _("Shut Down the Computer When Recordings Finish"))
        self._shutdown_after_item.Check(self._shutdown_after_recordings)
        menu.Bind(wx.EVT_MENU, self._on_toggle_shutdown_after_recordings, self._shutdown_after_item)
        self._add_recording_power_menu(menu)
        user_guide.set_menu_help(self, menu, "recordings")
        user_guide.set_menu_help(self, times_item, "recordings")
        user_guide.set_menu_help(self, format_menu, "recording-formats")
        user_guide.set_menu_help(self, schedule_item, "scheduled-recordings")
        user_guide.set_menu_help(self, padding_item, "schedule-padding")
        user_guide.set_menu_help(self, self._shutdown_after_item, "shutdown-after-recordings")
        self._recording_menu_items = (start_item, stop_item, stop_all_item)
        self._update_recording_menu_state()

    def _update_recording_menu_state(self):
        """Keep recording commands honest for the selected channel's live state."""
        # getattr rather than a direct call: the non-GUI test doubles that stand
        # in for the frame only supply the recorder and the menu items.
        sync = getattr(self, "_sync_internal_player_record_state", None)
        if callable(sync):
            sync()
        items = getattr(self, "_recording_menu_items", ())
        if len(items) != 3:
            return
        channel = self._selected_channel()
        is_recording = bool(channel and self.recorder.is_recording(self._channel_record_key(channel)))
        try:
            items[0].Enable(bool(channel) and not is_recording)
            items[1].Enable(is_recording)
            items[2].Enable(self.recorder.has_active())
        except Exception:
            LOG.debug("IPTVClient._update_recording_menu_state: ignored exception", exc_info=True)

    def _on_user_guide_menu(self, _event=None):
        """Help > User Guide: the guide from its beginning.

        F1 is the item's accelerator too. The app-wide char hook normally takes
        F1 first and opens the context topic; should a control swallow the key
        and let the accelerator fire instead, F1 is still held down right now.
        """
        if wx.GetKeyState(wx.WXK_F1):
            request_context_help(wx.Window.FindFocus())
            return
        show_user_guide(self, user_guide.DEFAULT_TOPIC)

    def _list_help_topic(self, live_topic: str) -> str:
        """F1 topic for the category and channel lists, which also browse VOD."""
        return "video-on-demand" if getattr(self, "view_mode", "live") == "vod" else live_topic

    def _show_about_dialog(self, _event=None):
        """Show the accessible, keyboard-navigable About dialog."""
        dlg = AccessibleAboutDialog(self)
        try:
            dlg.ShowModal()
        finally:
            dlg.Destroy()

    def _report_issue(self, _event=None):
        """Help > Report an issue on GitHub."""
        report_issue(self)

    def _show_changelog_dialog(self, _event=None):
        """Help > What's New: browse the release history bundled with the app."""
        dlg = ChangelogDialog(self)
        try:
            dlg.ShowModal()
        finally:
            dlg.Destroy()

    def _show_epg_dialog(self, channel, channel_name, programmes):
        if not programmes:
            message_box(_("No upcoming schedule found for this channel."), _("EPG"), wx.OK | wx.ICON_INFORMATION)
            return
        try:
            dlg = ChannelEPGDialog(self, channel_name, programmes, schedule_callback=self._schedule_program_recording, channel=channel,
                                   reminder_callback=getattr(self, "_set_programme_reminder", None))
        except Exception:
            # This runs inside a wx.CallAfter from the fetch thread, so an
            # exception here would otherwise vanish silently: the View EPG
            # item appears to do nothing at all. Surface it instead.
            LOG.exception("ChannelEPGDialog failed to build for %s", channel_name)
            message_box(
                _("Could not open the EPG window: {error}").format(error=sys.exc_info()[1]),
                _("Error"), wx.OK | wx.ICON_ERROR)
            return
        try:
            dlg.ShowModal()
        finally:
            dlg.Destroy()

    def on_toggle_min_to_tray(self, event):
        if platform.system() == "Linux":
            self.minimize_to_tray = not self.minimize_to_tray
        else:
            self.minimize_to_tray = self.min_to_tray_item.IsChecked()
        self.config["minimize_to_tray"] = self.minimize_to_tray
        save_config(self.config)

    def _apply_channel_url_visibility(self) -> None:
        """Show or hide the stream-URL field and re-lay-out its column.

        Hiding it also takes it out of tab traversal, which is the point: with
        the field off the episode description is the last control in the ring,
        and Tab from it wraps to the top instead of landing on a URL nobody
        asked to see.
        """
        ctrl = getattr(self, "url_display", None)
        if ctrl is None:
            return
        try:
            ctrl.Show(bool(self.show_channel_url))
            parent = ctrl.GetParent()
            if parent is not None:
                parent.Layout()
        except Exception:
            LOG.debug("IPTVClient._apply_channel_url_visibility: ignored exception", exc_info=True)

    def on_toggle_show_channel_url(self, event):
        self.show_channel_url = event.IsChecked()
        self.config["show_channel_url"] = self.show_channel_url
        save_config(self.config)
        self._apply_channel_url_visibility()
        if self.show_channel_url:
            self.on_highlight()

    def on_toggle_show_player_on_enter(self, event):
        self.show_player_on_enter = event.IsChecked()
        self.config["show_player_on_enter"] = self.show_player_on_enter
        save_config(self.config)
        if not self.show_player_on_enter:
            frame = getattr(self, "_internal_player_frame", None)
            if frame and frame.IsShown():
                frame.Hide()

    def _on_select_language(self, code: str):
        """Persist the chosen UI language and prompt for a restart to fully apply it."""
        if code == i18n.get_language():
            return
        self.config["language"] = code
        save_config(self.config)
        # Activate immediately so the confirmation (and any new dialogs) use the new language.
        i18n.set_language(code)
        message_box(
            _("The language has been changed. Please restart Accessible IPTV Client "
              "for the change to take full effect."),
            _("Language"),
            wx.OK | wx.ICON_INFORMATION,
        )

    def on_toggle_auto_check_updates(self, event):
        self.auto_check_updates = event.IsChecked()
        self.config["auto_check_updates"] = self.auto_check_updates
        save_config(self.config)

    def on_check_updates(self, _):
        self._start_update_check(interactive=True)

    def _update_flow_busy(self) -> bool:
        """True while an update prompt or download already owns the screen."""
        return bool(getattr(self, "_update_prompt_open", False)
                    or getattr(self, "_update_in_progress", False)
                    or getattr(self, "_update_install_pending", False)
                    or getattr(self, "_update_progress_dlg", None) is not None)

    def _start_update_check(self, interactive: bool):
        if self._update_flow_busy():
            if interactive:
                message_box(_("An update is already in progress."), _("Updates"),
                            wx.OK | wx.ICON_INFORMATION)
            return
        if self._update_check_inflight:
            if interactive:
                message_box(_("Update check is already running."), _("Updates"), wx.OK | wx.ICON_INFORMATION)
            return
        self._update_check_inflight = True
        threading.Thread(target=self._check_updates_worker, args=(interactive,), daemon=True).start()

    def _check_updates_worker(self, interactive: bool):
        try:
            if platform.system() != "Windows":
                raise updater.UpdateError(_("Updates are only supported on Windows builds."))
            if not getattr(sys, "frozen", False):
                raise updater.UpdateError(_("Updates are only available in the packaged build."))

            timeout = (
                _MANUAL_UPDATE_HTTP_TIMEOUT_SECONDS
                if interactive
                else _AUTO_UPDATE_HTTP_TIMEOUT_SECONDS
            )
            release = updater.fetch_latest_release(
                app_meta.FORGEJO_OWNER,
                app_meta.FORGEJO_REPO,
                timeout=timeout,
            )
            tag = release.get("tag_name") or ""
            latest_version = updater.normalize_version_tag(tag)
            if not latest_version:
                raise updater.UpdateError(_("Latest release tag is missing or invalid."))

            current_version = app_meta.APP_VERSION
            if not updater.is_newer_version(current_version, latest_version):
                if interactive:
                    wx.CallAfter(
                        message_box,
                        _("{app} is up to date (v{version}).").format(
                            app=app_meta.APP_DISPLAY_NAME, version=current_version),
                        _("Updates"),
                        wx.OK | wx.ICON_INFORMATION,
                    )
                return

            notes = release.get("body") or ""
            wx.CallAfter(self._prompt_update, latest_version, current_version, notes, release)
        except updater.UpdateError as exc:
            # Log it too: the dialog is gone in seconds, and an unlogged
            # "check your connection" failure cannot be diagnosed afterwards.
            LOG.warning("Update check failed: %s", exc)
            if interactive:
                wx.CallAfter(
                    message_box,
                    _("Update check failed: {error}").format(error=exc),
                    _("Updates"),
                    wx.OK | wx.ICON_ERROR,
                )
        except Exception as exc:
            # A non-UpdateError here (a malformed response, a read error the
            # updater did not convert) used to kill this thread silently, so
            # a manual check appeared to do nothing at all.
            LOG.exception("Update check failed unexpectedly: %s", exc)
            if interactive:
                wx.CallAfter(
                    message_box,
                    _("Update check failed: {error}").format(error=exc),
                    _("Updates"),
                    wx.OK | wx.ICON_ERROR,
                )
        finally:
            if not interactive:
                self._record_auto_update_check_attempt()
            self._update_check_inflight = False

    def _prompt_update(self, latest_version: str, current_version: str, notes: str, release: Dict):
        # The check that produced this prompt was started before the running
        # update claimed the screen (the hourly timer fires regardless of what
        # the user is doing), so the guard has to be here as well as in
        # _start_update_check. Dropping the prompt is right: the download
        # already under way is for this same release or a newer one, and the
        # next check will offer whatever is left.
        if self._update_flow_busy():
            LOG.info("Skipping update prompt for v%s: an update is already in progress",
                     latest_version)
            return
        # Bodies published before v1.135.5 still carry commit prefixes ("fix: ").
        summary = updater.summarize_release_notes(
            release_notes.localize_notes(notes, clean=True))
        message = (
            _("Update available: v{latest} (current v{current}).").format(
                latest=latest_version, current=current_version)
            + "\n\n" + f"{summary}" + "\n\n"
            + _("Download and install now? The app will restart after the update.")
        )
        dlg = wx.MessageDialog(self, message, _("Update Available"), wx.YES_NO | wx.ICON_INFORMATION)
        self._update_prompt_open = True
        try:
            answer = dlg.ShowModal()
        finally:
            dlg.Destroy()
            self._update_prompt_open = False
        if answer == wx.ID_YES:
            self._start_update_download(release)

    def _start_update_download(self, release: Dict):
        self._update_progress_message = None
        self._update_in_progress = True
        self._update_cancel = threading.Event()
        self._update_progress_dlg = wx.ProgressDialog(
            _("Updating {app}").format(app=app_meta.APP_DISPLAY_NAME),
            _("Starting update..."),
            maximum=100,
            parent=self,
            style=wx.PD_APP_MODAL | wx.PD_CAN_ABORT | wx.PD_SMOOTH | wx.PD_ELAPSED_TIME,
        )
        threading.Thread(target=self._download_update_worker, args=(release,), daemon=True).start()

    def _report_update_progress(self, phase: str, fraction) -> bool:
        """Progress callback for the download worker thread.

        Marshals the update to the GUI thread and returns False if the user has
        pressed Cancel so the worker can abort.
        """
        wx.CallAfter(self._apply_update_progress, phase, fraction)
        cancel = getattr(self, "_update_cancel", None)
        return not (cancel is not None and cancel.is_set())

    def _fresh_update_message(self, text: str) -> str:
        """``text`` the first time the progress dialog is given it, "" after.

        wx re-sets the dialog's text every time a message is passed, even an
        unchanged one, and every re-set cuts NVDA off and starts it reading
        from the top again. The download phase went out on each progress tick
        and the install notice four times a second, so neither was ever heard
        to the end. An empty message tells wx to keep the current one.
        """
        if text and text != getattr(self, "_update_progress_message", None):
            self._update_progress_message = text
            return text
        return ""

    def _apply_update_progress(self, phase: str, fraction):
        dlg = getattr(self, "_update_progress_dlg", None)
        if not dlg:
            return
        try:
            message = self._fresh_update_message(phase)
            if fraction is None:
                keep_going, _skip = dlg.Pulse(message)
            else:
                pct = int(max(0.0, min(1.0, float(fraction))) * 100)
                keep_going, _skip = dlg.Update(pct, message)
            if not keep_going:
                cancel = getattr(self, "_update_cancel", None)
                if cancel is not None:
                    cancel.set()
        except Exception:
            LOG.debug("IPTVClient._apply_update_progress: ignored exception", exc_info=True)

    def _destroy_update_progress(self, *, end_flow: bool = True):
        dlg = getattr(self, "_update_progress_dlg", None)
        if dlg is not None:
            try:
                dlg.Destroy()
            except Exception:
                LOG.debug("IPTVClient._destroy_update_progress: ignored exception", exc_info=True)
        self._update_progress_dlg = None
        self._update_progress_message = None
        # Failure and cancel come through here, so this is where the gate
        # reopens. The success path passes end_flow=False: the update carries
        # on in the helper after this window goes away, and reopening the gate
        # would let a queued update prompt start a second one on top of it.
        if end_flow:
            self._update_in_progress = False

    def _download_update_worker(self, release: Dict):
        temp_root = None
        progress = self._report_update_progress
        try:
            progress(_("Checking for update details..."), None)
            manifest = updater.fetch_update_manifest(
                release,
                app_meta.UPDATE_MANIFEST_NAME,
                timeout=_MANUAL_UPDATE_HTTP_TIMEOUT_SECONDS,
            )
            if not updater.is_newer_version(app_meta.APP_VERSION, manifest.version):
                raise updater.UpdateError(_("Update manifest version is not newer than the current app."))

            temp_root = tempfile.mkdtemp(prefix=updater.UPDATE_TEMP_PREFIX)
            if is_windows_installed_build():
                if not manifest.installer_asset_filename or not manifest.installer_download_url or not manifest.installer_sha256:
                    raise updater.UpdateError(_("Update manifest is missing required fields."))

                installer_filename = os.path.basename(manifest.installer_asset_filename)
                if not installer_filename or installer_filename in (".", "..") or installer_filename != manifest.installer_asset_filename:
                    raise updater.UpdateError(_("Update manifest contains an unsafe installer filename."))
                installer_path = os.path.join(temp_root, installer_filename)
                progress(_("Downloading update..."), 0.0)
                digest = updater.download_file_with_sha256(
                    manifest.installer_download_url,
                    installer_path,
                    progress_cb=lambda fraction: progress(_("Downloading update..."), fraction),
                )
                progress(_("Verifying download..."), None)
                if digest.lower() != manifest.installer_sha256.lower():
                    raise updater.UpdateError(_("Downloaded update failed SHA-256 verification."))

                progress(_("Verifying signature..."), None)
                updater.verify_authenticode(installer_path, manifest.signing_thumbprints)

                helper_ps1_source = os.path.join(get_app_dir(), "update_helper.ps1")
                # PyInstaller 6+ onedir layout puts datas in _internal
                if not os.path.exists(helper_ps1_source):
                    helper_ps1_source = os.path.join(get_app_dir(), "_internal", "update_helper.ps1")

                if not os.path.exists(helper_ps1_source):
                    raise updater.UpdateError(_("Update helper is missing from this build."))

                helper_dir = os.path.join(temp_root, "helper")
                os.makedirs(helper_dir, exist_ok=True)
                helper_ps1 = os.path.join(helper_dir, "update_helper.ps1")
                shutil.copy2(helper_ps1_source, helper_ps1)

                progress(_("Preparing to restart..."), None)
                updater.write_update_pending(get_user_config_dir(), manifest.version)
                wx.CallAfter(
                    self._launch_installer_update_helper,
                    helper_ps1,
                    os.path.dirname(sys.executable),
                    installer_path,
                    os.path.basename(sys.executable),
                )
                return

            zip_filename = os.path.basename(manifest.asset_filename)
            if not zip_filename or zip_filename in (".", "..") or zip_filename != manifest.asset_filename:
                raise updater.UpdateError(_("Update manifest contains an unsafe asset filename."))
            zip_path = os.path.join(temp_root, zip_filename)
            progress(_("Downloading update..."), 0.0)
            digest = updater.download_file_with_sha256(
                manifest.download_url,
                zip_path,
                progress_cb=lambda fraction: progress(_("Downloading update..."), fraction),
            )
            progress(_("Verifying download..."), None)
            if digest.lower() != manifest.sha256.lower():
                raise updater.UpdateError(_("Downloaded update failed SHA-256 verification."))

            progress(_("Extracting update..."), None)
            extract_root = os.path.join(temp_root, "extracted")
            updater.safe_extract_zip(zip_path, extract_root)

            exe_name = os.path.basename(sys.executable)
            new_exe = updater.find_executable(extract_root, exe_name)
            if not new_exe:
                raise updater.UpdateError(_("Updated executable '{name}' not found in the package.").format(name=exe_name))

            progress(_("Verifying signature..."), None)
            updater.verify_authenticode(new_exe, manifest.signing_thumbprints)

            staging_dir = os.path.dirname(new_exe)
            install_dir = os.path.dirname(sys.executable)
            backup_dir = f"{install_dir}.bak.{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

            helper_ps1_source = os.path.join(get_app_dir(), "update_helper.ps1")
            # PyInstaller 6+ onedir layout puts datas in _internal
            if not os.path.exists(helper_ps1_source):
                helper_ps1_source = os.path.join(get_app_dir(), "_internal", "update_helper.ps1")

            if not os.path.exists(helper_ps1_source):
                raise updater.UpdateError(_("Update helper is missing from this build."))

            helper_dir = os.path.join(temp_root, "helper")
            os.makedirs(helper_dir, exist_ok=True)
            helper_ps1 = os.path.join(helper_dir, "update_helper.ps1")
            shutil.copy2(helper_ps1_source, helper_ps1)

            progress(_("Preparing to restart..."), None)
            updater.write_update_pending(get_user_config_dir(), manifest.version)
            wx.CallAfter(
                self._launch_update_helper,
                helper_ps1,
                install_dir,
                staging_dir,
                backup_dir,
                exe_name,
            )
        except updater.UpdateCancelled:
            wx.CallAfter(self._destroy_update_progress)
            if temp_root:
                shutil.rmtree(temp_root, ignore_errors=True)
        except updater.UpdateError as exc:
            LOG.warning("Update download failed: %s", exc)
            wx.CallAfter(self._destroy_update_progress)
            wx.CallAfter(
                message_box,
                _("Update failed: {error}").format(error=exc),
                _("Update Error"),
                wx.OK | wx.ICON_ERROR,
            )
            if temp_root:
                try:
                    shutil.rmtree(temp_root, ignore_errors=True)
                except Exception:
                    LOG.debug("IPTVClient._download_update_worker: ignored exception", exc_info=True)
        except Exception as exc:
            # Never leave the modal progress dialog stuck on an unexpected
            # error (socket timeouts, subprocess failures, etc.).
            LOG.exception("Update worker failed unexpectedly: %s", exc)
            wx.CallAfter(self._destroy_update_progress)
            wx.CallAfter(
                message_box,
                _("Update failed: {error}").format(error=exc),
                _("Update Error"),
                wx.OK | wx.ICON_ERROR,
            )
            if temp_root:
                try:
                    shutil.rmtree(temp_root, ignore_errors=True)
                except Exception:
                    LOG.debug("IPTVClient._download_update_worker: ignored exception", exc_info=True)

    def _launch_installer_update_helper(
        self,
        helper_ps1: str,
        install_dir: str,
        installer_path: str,
        exe_name: str,
    ):
        ready_path = self._update_handoff_ready_path(helper_ps1)
        helper_args = [
            "-ParentPid",
            str(os.getpid()),
            "-InstallDir",
            install_dir,
            "-InstallerPath",
            installer_path,
            "-ExeName",
            exe_name,
            "-ReadyFile",
            ready_path,
            "-Language",
            self._update_helper_language(),
        ]
        # Say what is about to happen in the progress dialog that is already on
        # screen rather than in a box the user has to dismiss. The helper only
        # waits 30 seconds for this process to exit before killing it, and a
        # modal warning left unread used to eat that entire window.
        self._show_update_installing_progress()
        try:
            updater.launch_update_helper(helper_ps1, helper_args)
        except OSError as exc:
            self._destroy_update_progress()
            updater.clear_update_pending(get_user_config_dir())
            message_box(
                _("Update failed to start: {error}").format(error=exc),
                _("Update Error"),
                wx.OK | wx.ICON_ERROR,
            )
            return
        self._update_install_pending = True
        self._close_for_update_install(ready_path)

    def _launch_update_helper(
        self,
        helper_ps1: str,
        install_dir: str,
        staging_dir: str,
        backup_dir: str,
        exe_name: str,
    ):
        ready_path = self._update_handoff_ready_path(helper_ps1)
        helper_args = [
            "-ParentPid",
            str(os.getpid()),
            "-InstallDir",
            install_dir,
            "-StagingDir",
            staging_dir,
            "-BackupDir",
            backup_dir,
            "-ExeName",
            exe_name,
            "-ReadyFile",
            ready_path,
            "-Language",
            self._update_helper_language(),
        ]
        # Say what is about to happen in the progress dialog that is already on
        # screen rather than in a box the user has to dismiss. The helper only
        # waits 30 seconds for this process to exit before killing it, and a
        # modal warning left unread used to eat that entire window.
        self._show_update_installing_progress()
        try:
            updater.launch_update_helper(helper_ps1, helper_args)
        except OSError as exc:
            self._destroy_update_progress()
            updater.clear_update_pending(get_user_config_dir())
            message_box(
                _("Update failed to start: {error}").format(error=exc),
                _("Update Error"),
                wx.OK | wx.ICON_ERROR,
            )
            return
        self._update_install_pending = True
        self._close_for_update_install(ready_path)

    @staticmethod
    def _update_helper_language() -> str:
        language = i18n.resolved_language()
        return language if language in ("en", *i18n.SHIPPED_CATALOGS) else "en"

    def _show_update_installing_progress(self) -> None:
        """Carry the download dialog straight into the install, no click.

        The installer deletes and rewrites the app directory, so while it runs
        the executable on disk cannot start at all - it fails with "Failed to
        load Python DLL ... python314.dll". Saying so still matters; making the
        user dismiss a box to say it does not, and that dismissal used to have
        to happen inside the 30 seconds update_helper.ps1 waits for us to quit.

        The notice goes out in a fresh progress dialog, not as new text in the
        download one: NVDA reads a progress dialog's text when the dialog
        appears and says nothing when the text of one already on screen
        changes, so the notice set on the download dialog was never spoken.
        After that the dialog is only pulsed - re-sending the text would
        restart NVDA mid-sentence.
        """
        dlg = getattr(self, "_update_progress_dlg", None)
        if dlg is None:
            return
        message = _("Installing the update. {app} will close and start again by "
                    "itself - please do not open it yourself in the "
                    "meantime.").format(app=app_meta.APP_DISPLAY_NAME)
        try:
            if self._fresh_update_message(message):
                # Built before the old one goes, so focus moves straight from
                # one to the other. No Cancel: the helper is already on its way.
                replacement = wx.ProgressDialog(
                    _("Updating {app}").format(app=app_meta.APP_DISPLAY_NAME),
                    message,
                    maximum=100,
                    parent=self,
                    style=wx.PD_APP_MODAL | wx.PD_SMOOTH | wx.PD_ELAPSED_TIME,
                )
                self._update_progress_dlg = replacement
                dlg.Destroy()
                dlg = replacement
            dlg.Pulse()
        except Exception:
            LOG.debug("IPTVClient._show_update_installing_progress: ignored exception",
                      exc_info=True)

    @staticmethod
    def _update_handoff_ready_path(helper_ps1: str) -> str:
        """Where the helper reports that its own status window is on screen."""
        return os.path.join(os.path.dirname(helper_ps1), "update_window_ready")

    def _close_for_update_install(self, ready_path: Optional[str] = None) -> None:
        """Quit for the installer - but not before the helper's window is up.

        The app has to exit for the install to run, so its own progress dialog
        cannot survive the update; the helper owns a status window that can.
        Closing on a fixed timer raced that window into existence: PowerShell
        needs a second or two to start and load WinForms, and for the whole of
        that gap there was nothing on screen and nothing for a screen reader to
        read. So wait for the helper to say its window is showing, then linger
        the usual moment on top of it, so the two windows overlap instead of
        leaving a hole between them. The wait is capped: a helper that never
        reports in must not strand the user in a dialog that will not close.
        """
        deadline = time.monotonic() + _UPDATE_HANDOFF_MAX_WAIT_SECONDS

        def wait_for_helper_window():
            if (ready_path and not os.path.exists(ready_path)
                    and time.monotonic() < deadline):
                # Keep pulsing: an un-updated progress dialog is the thing that
                # goes grey and stops answering while we sit here.
                self._show_update_installing_progress()
                wx.CallLater(_UPDATE_HANDOFF_POLL_MS, wait_for_helper_window)
                return
            wx.CallLater(_UPDATE_HANDOFF_LINGER_MS, self._finish_update_handoff)

        wait_for_helper_window()

    def _finish_update_handoff(self) -> None:
        # end_flow=False: the update is not over, it carries on in the helper,
        # so the gate stays shut until this process actually exits.
        self._destroy_update_progress(end_flow=False)
        self.Close()

    def _report_finished_update(self) -> None:
        """Report an update that was in progress at our last exit, if it failed."""
        config_dir = get_user_config_dir(create=False)
        pending = updater.read_update_pending(config_dir)
        if not pending:
            return
        updater.clear_update_pending(config_dir)
        target = str(pending.get("version") or "").strip()
        if not target:
            return
        current = app_meta.APP_VERSION
        try:
            if self.IsShown():
                self._force_foreground()
        except Exception:
            LOG.debug("IPTVClient._report_finished_update: could not take the foreground",
                      exc_info=True)
        if updater.is_newer_version(current, target):
            # We came back on the old version: the install did not land.
            message_box(
                _("The update to v{version} did not finish, so {app} is still "
                  "v{current}. You can try again from Help > Check for "
                  "Updates...").format(
                      version=target, app=app_meta.APP_DISPLAY_NAME, current=current),
                _("Update Not Completed"),
                wx.OK | wx.ICON_WARNING,
            )
            return
        # Success: say so once, then let the pending marker go. A screen
        # reader user otherwise has to infer completion from the fact that
        # the app came back at all, or go and check the version by hand.
        LOG.info("Update to v%s completed", current)
        message_box(
            _("{app} was successfully updated to v{version}.").format(
                app=app_meta.APP_DISPLAY_NAME, version=current),
            _("Update Complete"),
            wx.OK | wx.ICON_INFORMATION,
        )

    @staticmethod
    def _bool_pref(value, default: bool = False) -> bool:
        """Coerce config values that might be stored as bools/strings/ints."""
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return bool(value)
        if isinstance(value, str):
            return value.strip().lower() in {"1", "true", "yes", "on"}
        return bool(default)

    def show_tray_icon(self):
        self._tray_allow_restore = False
        self._cancel_tray_ready_timer()
        if not self.tray_icon:
            self.tray_icon = TrayIcon(
                self,
                on_restore=self.restore_from_tray,
                on_exit=self.request_exit,
                on_player_show=self._tray_show_player,
                on_player_toggle=self._tray_toggle_play_pause,
                on_player_stop=self._tray_stop_player,
                on_cast=self._tray_cast,
                on_record_stop=self._stop_all_recordings,
            )
        self.Hide()
        self._tray_ready_timer = wx.CallLater(250, self._enable_tray_restore)

    def watch_for_show_requests(self, config_dir: str) -> None:
        """Answer a second launch by coming to the front (see single_instance)."""
        self._show_request_dir = config_dir
        self._show_request_timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self._on_show_request_timer, self._show_request_timer)
        self._show_request_timer.Start(1000)

    def _on_show_request_timer(self, _event) -> None:
        if not single_instance.take_show_request(self._show_request_dir):
            return
        LOG.info("A second launch asked for the window; bringing it to the front.")
        self.bring_to_front()

    def bring_to_front(self) -> None:
        """Show the main window, from the tray if need be, and give it focus."""
        if self.tray_icon is not None or not self.IsShown():
            self.restore_from_tray()
            return
        if self.IsIconized():
            self.Iconize(False)
        self.Raise()
        self._force_foreground()
        wx.CallAfter(self._restore_focus_after_tray)

    def restore_from_tray(self):
        self._tray_allow_restore = False
        self._cancel_tray_ready_timer()
        # First, destroy the tray icon completely
        if self.tray_icon:
            try:
                self.tray_icon.dispose()
            except Exception:
                LOG.debug("IPTVClient.restore_from_tray: ignored exception", exc_info=True)
            self.tray_icon = None
        # Show and restore the window
        self.Show()
        self.Iconize(False)
        self.Raise()
        threading.Thread(target=self._refresh_now_playing_labels, daemon=True).start()
        # Delay focus operations to let the tray icon fully release
        wx.CallLater(150, self._complete_restore_from_tray)
    
    def _complete_restore_from_tray(self):
        """Complete restore after tray icon is destroyed."""
        # Force window to foreground using Windows API for proper focus
        self._force_foreground()
        # Set focus to channel list for screen reader accessibility
        wx.CallAfter(self._restore_focus_after_tray)
        # Additional delayed attempt
        wx.CallLater(100, self._restore_focus_after_tray)

    def _force_foreground(self):
        """Force window to foreground on Windows using native API."""
        if platform.system() != "Windows":
            try:
                self.SetFocus()
            except Exception:
                LOG.debug("IPTVClient._force_foreground: ignored exception", exc_info=True)
            return
        try:
            import ctypes
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            hwnd = self.GetHandle()
            SW_RESTORE = 9
            SW_SHOW = 5
            SWP_NOMOVE = 0x0002
            SWP_NOSIZE = 0x0001
            HWND_TOP = 0
            
            # Get our thread ID
            current_tid = kernel32.GetCurrentThreadId()
            
            # Get the foreground window's thread
            foreground_hwnd = user32.GetForegroundWindow()
            foreground_tid = user32.GetWindowThreadProcessId(foreground_hwnd, None)
            
            # Attach our thread to the foreground thread
            attached = False
            if foreground_tid and foreground_tid != current_tid:
                attached = user32.AttachThreadInput(foreground_tid, current_tid, True)
            
            try:
                # Show and restore the window
                user32.ShowWindow(hwnd, SW_RESTORE)
                user32.ShowWindow(hwnd, SW_SHOW)
                
                # Move window to top of Z-order
                user32.SetWindowPos(hwnd, HWND_TOP, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)

                # No synthetic Alt press here. It is the well-known trick for
                # unlocking SetForegroundWindow, and it is also exactly what
                # opens a menu bar: every restore from the tray, every second
                # copy brought to the front and every finished update pressed
                # Alt for the user and left them in the menu instead of in the
                # channel list. AttachThreadInput above already gives us the
                # right to take the foreground.

                # Set foreground and focus
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)
                user32.SetActiveWindow(hwnd)
                user32.SetFocus(hwnd)
            finally:
                # Detach threads if we attached
                if attached:
                    user32.AttachThreadInput(foreground_tid, current_tid, False)
        except Exception:
            # Fallback to wx method if Windows API fails
            try:
                self.SetFocus()
            except Exception:
                LOG.debug("IPTVClient._force_foreground: ignored exception", exc_info=True)

    def _restore_focus_after_tray(self):
        """Set focus to channel list - used after restore from tray."""
        try:
            if self.IsShown() and not self.IsIconized():
                # Ensure window is in foreground first
                self._force_foreground()
                # Focus the channel list control
                self.channel_list.SetFocus()
                # Set a selection to ensure something is selected
                if self.channel_list.GetCount() > 0:
                    sel = self.channel_list.GetSelection()
                    if sel == wx.NOT_FOUND:
                        self.channel_list.SetSelection(0)
                        sel = 0
                    # Notify screen readers of the focus change on the list control
                    if platform.system() == "Windows":
                        try:
                            import ctypes
                            user32 = ctypes.windll.user32
                            list_hwnd = self.channel_list.GetHandle()
                            EVENT_OBJECT_FOCUS = 0x8005
                            EVENT_OBJECT_SELECTION = 0x8006
                            OBJID_CLIENT = -4
                            CHILDID_SELF = 0
                            # Fire focus event on the list
                            user32.NotifyWinEvent(EVENT_OBJECT_FOCUS, list_hwnd, OBJID_CLIENT, CHILDID_SELF)
                            # Fire selection event on the selected item (1-indexed for MSAA)
                            user32.NotifyWinEvent(EVENT_OBJECT_SELECTION, list_hwnd, OBJID_CLIENT, sel + 1)
                        except Exception:
                            LOG.debug("IPTVClient._restore_focus_after_tray: ignored exception", exc_info=True)
        except Exception:
            LOG.debug("IPTVClient._restore_focus_after_tray: ignored exception", exc_info=True)

    def _tray_show_player(self):
        try:
            frame = self._ensure_internal_player()
        except Exception:
            return
        frame.Enable(True)
        frame.Show()
        frame.Raise()

    def _tray_toggle_play_pause(self):
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            wx.CallAfter(frame._on_toggle_pause)

    def _tray_stop_player(self):
        IPTVClient._cancel_pending_portal_playback(self)
        close_buffer = getattr(self, '_close_live_buffer_player', None)
        if callable(close_buffer):
            close_buffer()
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            wx.CallAfter(lambda: frame.stop(manual=True))

    def _tray_cast(self):
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            wx.CallAfter(lambda: frame._on_cast())

    def _menu_show_player(self, _=None):
        if not self._internal_player_has_media():
            return
        try:
            frame = self._ensure_internal_player()
        except Exception:
            return
        frame.Enable(True)
        frame.Show()
        frame.Raise()

    def _internal_player_has_media(self) -> bool:
        """True while the built-in player has a stream loaded.

        Loaded means playing, paused or stopped with something to resume -
        the same test Play/Pause uses. No player window, or one with nothing
        in it, is nothing to show, pause, stop or cast.
        """
        frame = getattr(self, "_internal_player_frame", None)
        if not frame:
            return False
        try:
            if getattr(frame, "_destroyed", False):
                return False
            return bool(frame._current_url or frame._last_resolved_url)
        except Exception:
            return False

    def _sync_player_controls_menu(self) -> None:
        """Grey out the Player menu while there is nothing to control.

        A command that silently does nothing reads, to a screen reader, just
        like one that is broken; a greyed-out item is announced as
        unavailable before the user ever presses it.
        """
        loaded = self._internal_player_has_media()
        for item in getattr(self, "_player_control_items", ()):
            try:
                item.Enable(loaded)
            except Exception:
                LOG.debug("IPTVClient._sync_player_controls_menu: ignored exception", exc_info=True)

    def _show_catchup_downloads(self, _event=None) -> None:
        """Bring a catch-up download window back into view and focus.

        With several downloads running, each use moves on to the next window,
        the way Ctrl+F6 steps between documents.
        """
        dialogs = [dlg for dlg in list(getattr(self, "_catchup_downloads", {}).values()) if dlg]
        if not dialogs:
            return
        current = -1
        for index, dlg in enumerate(dialogs):
            try:
                if dlg.IsShown() and dlg.IsActive():
                    current = index
                    break
            except Exception:
                LOG.debug("IPTVClient._show_catchup_downloads: ignored exception", exc_info=True)
        dialogs[(current + 1) % len(dialogs)].reveal()

    def _on_filter_focus(self, event):
        self._filter_focus_gen = getattr(self, "_filter_focus_gen", 0) + 1
        event.Skip()

    def _on_filter_char_hook(self, event):
        """Apply the search filter on Tab from the filter box, like Enter does.

        Enter is consumed by EVT_TEXT_ENTER, so Tab is intercepted here and
        routed through the same path. apply_filter always leaves focus on the
        channel list when there is something to show, which is the natural
        Tab target after a search; with an empty box (or no results) it calls
        _focus_after_filter, which falls back to normal navigation when the
        list cannot take focus.

        Shift+Tab is the backward edge of the manual focus ring: the group
        list's Tab rule sends focus here, so Shift+Tab returns there. Without
        this, default traversal just moves the caret inside the text control
        and the search field is a trap in both directions.
        """
        if event.GetKeyCode() == wx.WXK_TAB and not event.HasAnyModifiers():
            self.apply_filter()
            self._focus_after_filter()
            return
        if event.GetKeyCode() == wx.WXK_TAB and event.ShiftDown():
            self.group_list.SetFocus()
            return
        # Ordinary typing in the filter box is interaction: result
        # publication and refreshes yield to it (#108).
        _gate = getattr(self, "_work_gate", None)
        if _gate is not None:
            _gate.note_interaction()
        event.Skip()

    def _focus_after_filter(self):
        """Focus the channel list after a search, falling back to normal
        navigation when it cannot take focus (no rows). Called from the
        filter box so Tab never leaves the user stuck in the search field."""
        if self.channel_list.GetCount() > 0:
            self.channel_list.SetFocus()
            return
        # Nothing to focus: let the default navigation cycle move on instead
        # of swallowing the Tab and trapping the caret in the search field.
        nav = wx.NavigationKeyEvent()
        nav.SetDirection(wx.NavigationKeyEvent.IsForward)
        nav.SetCurrentFocus(self.filter_box)
        nav.SetFromTab(True)
        self.GetEventHandler().ProcessEvent(nav)

    def _menu_toggle_player(self, _=None):
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            try:
                destroyed = bool(getattr(frame, "_destroyed", False))
                has_media = bool(frame._current_url or frame._last_resolved_url)
            except Exception:
                destroyed, has_media = True, False
            if not destroyed and has_media:
                # A stream is loaded (playing, paused, or stopped, visible or
                # hidden): toggle it. _on_toggle_pause also resumes after a
                # manual stop or a stream that ended.
                frame._on_toggle_pause()
                return
            # Nothing is loaded: Play/Pause plays the selected channel, like
            # pressing Enter, instead of doing nothing.
            self.play_selected()
            return
        self.play_selected()

    def _menu_stop_player(self, _=None):
        IPTVClient._cancel_pending_portal_playback(self)
        close_buffer = getattr(self, '_close_live_buffer_player', None)
        if callable(close_buffer):
            close_buffer()
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            frame.stop(manual=True)

    def _menu_cast_from_player(self, _=None):
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            frame._on_cast()

    def _adjust_internal_volume(self, delta: int):
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            wx.CallAfter(frame._adjust_volume, delta)

    def request_exit(self, _event=None):
        """Exit on purpose, from the menu, Ctrl+Q or the tray icon.

        Closing when "Minimize to System Tray" is on hides the window instead of
        quitting, which is right for the close button but wrong for Exit: with
        the flag unset, File > Exit looked like it had quit while the app kept
        running and its scheduled recordings kept waiting.  The flag also keeps
        the normal close path, so the scheduled-recording warning still applies.
        """
        self._exit_requested = True
        self.Close()

    def _enable_tray_restore(self):
        self._tray_ready_timer = None
        if self.tray_icon:
            self._tray_allow_restore = True

    def _cancel_tray_ready_timer(self):
        if self._tray_ready_timer:
            try:
                self._tray_ready_timer.Stop()
            except Exception:
                LOG.debug("IPTVClient._cancel_tray_ready_timer: ignored exception", exc_info=True)
            self._tray_ready_timer = None

    def on_minimize(self, event):
        if self.minimize_to_tray and event.IsIconized():
            wx.CallAfter(self.show_tray_icon)
        else:
            event.Skip()

    def on_close(self, event):
        if getattr(self, "_closing_application", False):
            if event.CanVeto():
                event.Veto()
            return
        if (self.minimize_to_tray and not self._update_install_pending
                and not self._exit_forced
                and not self._exit_requested):
            wx.CallAfter(self.show_tray_icon)
            event.Veto()
        else:
            # Warn before an exit that would stop a running download or drop
            # scheduled recordings. The tray path above keeps the app (and
            # anything it is doing) alive, so it needs no warning; finished
            # recordings keep their own detached-finalize behaviour.
            if (event.CanVeto() and not self._update_install_pending
                    and not self._exit_forced):
                confirm_reminders = getattr(self, '_confirm_reminder_exit', None)
                if callable(confirm_reminders) and not confirm_reminders():
                    self._exit_requested = False
                    event.Veto()
                    return
                pending_jobs = self._upcoming_dvr_jobs()
                if self.recorder.has_active():
                    active = self.recorder.list_active()
                    titles = "\n".join(str(rec.title) for rec in active
                                       if rec.id not in self._catchup_downloads)
                    if titles and message_box(
                            _("Exiting will stop these recordings:\n{titles}\n\nExit anyway?").format(titles=titles),
                            _("Recordings in progress"), wx.YES_NO | wx.NO_DEFAULT | wx.ICON_WARNING) != wx.YES:
                        self._exit_requested = False
                        event.Veto()
                        return
                if pending_jobs:
                    # Include the local recording window with every title.  A title
                    # alone does not tell a screen-reader user which scheduled item
                    # would be skipped, particularly when several episodes share a
                    # name.
                    names = "\n\n".join(
                        "{title}\n{time}".format(
                            title=str(job.get("display_title") or job.get("title") or "?"),
                            time=self._schedule_window_label(job),
                        )
                        for job in pending_jobs)
                    if self.recorder.has_active():
                        warning = _(
                            "A recording is in progress and {count} recording "
                            "is still scheduled.\n\n{names}\n\nThe app must "
                            "stay open to start them. Exit anyway?").format(
                                count=len(pending_jobs), names=names)
                    else:
                        warning = _(
                            "{count} recording is scheduled but has not started "
                            "yet.\n\n{names}\n\nThe app must stay open to start "
                            "it. Exit anyway?").format(
                                count=len(pending_jobs), names=names)
                    if message_box(
                            warning,
                            _("Scheduled recordings"),
                            wx.YES_NO | wx.ICON_WARNING) != wx.YES:
                        self._exit_requested = False
                        event.Veto()
                        return
                # A running download is warned about on its own: a scheduled
                # recording must not hide it, or the download is truncated
                # without the user ever being asked.
                if self._catchup_downloads:
                    answer = message_box(
                        _("A download is still in progress.\n\n"
                          "If you exit now it will stop, and only the part captured "
                          "so far is kept.\n\nExit anyway?"),
                        _("Download in progress"), wx.YES_NO | wx.ICON_QUESTION)
                    if answer != wx.YES:
                        self._exit_requested = False
                        event.Veto()
                        return
            self._closing_application = True
            for request in getattr(self, "_pending_recording_starts", {}).values():
                request.set()
            getattr(self, "_pending_recording_starts", {}).clear()
            self._suppress_recording_notifications = True
            worker = getattr(self, "_portal_playback_worker", None)
            if worker is not None:
                worker.close()
            _gate = getattr(self, "_work_gate", None)
            if _gate is None:
                _gate = self._work_gate = responsiveness.WorkGate()
            self._search_token = _gate.begin("search").generation
            self._populate_token += 1
            set_modal_box_closed_hook(None)
            # Ensure poll timer stopped on exit
            try:
                self._stop_now_playing_timer()
            except Exception:
                LOG.debug("IPTVClient.on_close: ignored exception", exc_info=True)
            try:
                self._stop_update_check_timer()
            except Exception:
                LOG.debug("IPTVClient.on_close: ignored exception", exc_info=True)
            try:
                self._cancel_epg_autostart_timer()
            except Exception:
                LOG.debug("IPTVClient.on_close: ignored exception", exc_info=True)
            if hasattr(self, "_epg_executor"):
                self._epg_executor.shutdown(wait=False)
            stop_searches = getattr(self, '_stop_saved_searches', None)
            if callable(stop_searches):
                stop_searches()
            stop_reminders = getattr(self, '_stop_reminders', None)
            if callable(stop_reminders):
                stop_reminders()
            try:
                if self._release_recordings_on_exit():
                    return
            except Exception:
                LOG.debug("IPTVClient.on_close: ignored exception", exc_info=True)
            IPTVClient._finish_application_exit(self)

    def _finish_application_exit(self):
        recording_power = getattr(self, "_recording_power", None)
        if recording_power is not None:
            recording_power.close()
        shutdown_buffers = getattr(self, '_shutdown_live_buffers', None)
        if callable(shutdown_buffers):
            shutdown_buffers()
        try:
            self._subtitle_output_timer.Stop()
            self._subtitle_session.cancel_session(stop_playback=True)
        except Exception:
            LOG.debug("IPTVClient.on_close: subtitle adapter close failed", exc_info=True)
        try:
            self._app_tts.close()
        except Exception:
            LOG.debug("IPTVClient.on_close: app TTS close failed", exc_info=True)
        if self.caster:
            self.caster.stop()
        try:
            # The proxy's FFmpeg converters are child processes: nothing
            # else stopped them, so they outlived the app, kept the
            # provider's stream slot and kept writing segments into their
            # temp folder. The firewall rule the proxy added goes with them.
            from stream_proxy import stop_proxy
            stop_proxy()
        except Exception:
            LOG.debug("IPTVClient.on_close: proxy stop failed", exc_info=True)
        if self.tray_icon:
            try:
                self.tray_icon.dispose()
            except Exception:
                LOG.debug("IPTVClient.on_close: ignored exception", exc_info=True)
            self.tray_icon = None
        frame = getattr(self, "_internal_player_frame", None)
        if frame is not None:
            try:
                frame.Destroy()
            except Exception:
                LOG.debug("IPTVClient.on_close: ignored exception", exc_info=True)
            self._internal_player_frame = None
        self.Destroy()

    def _select_player(self, player):
        self.default_player = player
        self.config["media_player"] = player
        save_config(self.config)
        self._sync_player_menu_from_config()

    def _select_custom_player(self, _):
        dlg = CustomPlayerDialog(self, self.config.get("custom_player_path", ""))
        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath().strip()
            if path:
                self.custom_player_path = path
                self.default_player = "Custom"
                self.config["media_player"] = "Custom"
                self.config["custom_player_path"] = path
                save_config(self.config)
        dlg.Destroy()
        self._sync_player_menu_from_config()

    def on_channel_key(self, event):
        # Kept for compatibility; EVT_KEY_DOWN handler above is the reliable path
        key = event.GetKeyCode()
        if key == wx.WXK_TAB:
            if event.ShiftDown():
                self.filter_box.SetFocus()
            else:
                # The episode description is always present, so it is always
                # the next stop; Shift+Tab from there comes straight back
                # here. The stream-URL field, which the user can switch off,
                # sits one Tab further on.
                self.episode_description_field.SetFocus()
        elif key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self.play_selected()
        elif key in (wx.WXK_LEFT, wx.WXK_RIGHT):
            return
        else:
            event.Skip()

    def on_playlist_scope_key(self, event):
        self._scope_mouse_armed = False
        if event.GetKeyCode() == wx.WXK_ESCAPE:
            self.playlist_scope_combo.SetSelection(self._combo_index_for_scope(self.playlist_scope))
            return
        if event.GetKeyCode() in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self.on_playlist_scope_changed(event)
            return
        if event.GetKeyCode() == wx.WXK_TAB:
            if not event.ShiftDown():
                # Let wx move to Categories before the view is rebuilt.
                scope = _scope_for_combo_selection(self.playlist_sources, self.playlist_scope_combo.GetSelection())
                wx.CallAfter(self.on_playlist_scope_changed, True, scope)
            event.Skip()
            return
        # Native arrows announce choices; traversal includes search and details.
        event.Skip()

    def on_group_key(self, event):
        key = event.GetKeyCode()
        if key in (wx.WXK_UP, wx.WXK_DOWN, wx.WXK_HOME, wx.WXK_END,
                   wx.WXK_PAGEUP, wx.WXK_PAGEDOWN):
            # Navigate the category list: let the native listbox move the
            # selection (NVDA announces the tree item's level and state) but do
            # NOT repopulate the channel list or move focus. Enter/Tab activate.
            event.Skip()
            return
        if key == wx.WXK_TAB and event.ShiftDown():
            self.playlist_scope_combo.SetFocus()
            return
        if key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER, wx.WXK_TAB):
            activated = self._activate_selected_group()
            if key == wx.WXK_TAB:
                self.filter_box.SetFocus()
            elif activated:
                self.channel_list.SetFocus()
            return
        if key in (wx.WXK_LEFT, wx.WXK_RIGHT):
            if wx.Platform == "__WXMAC__" and event.GetModifiers() != wx.MOD_NONE:
                event.Skip()
            elif key == wx.WXK_LEFT:
                self.group_list.navigate_left()
            else:
                self.group_list.navigate_right()
            return
        event.Skip()

    def _activate_selected_group(self) -> bool:
        """Switch the channel list to the selected category and move focus there.

        False when the selection is only a branch of the hierarchy: Enter
        expanded it, and the user stays in the tree.
        """
        if self.group_list.GetSelection() == wx.NOT_FOUND:
            # A hierarchy-only parent is navigation, not a playlist category.
            # Enter/Tab expands it without unexpectedly showing All Channels.
            toggle = getattr(self.group_list, "ToggleSelectedBranch", None)
            if callable(toggle):
                toggle()
            return False
        self.on_group_select()
        # An empty scope combo has no selection: repopulating would fire
        # EVT_LIST_ITEM_SELECTED on a negative selection and crash here.
        if self.playlist_scope_combo.GetSelection() == wx.NOT_FOUND:
            return False
        if self.channel_list.GetCount() > 0:
            self.channel_list.SetFocus()
        return True

    def _on_group_activated(self, _event):
        # Mouse activation of a category follows the same path as Enter/Tab.
        self._activate_selected_group()

    def _append_search_results_chunked(self, channels: List[Dict[str, str]], token: int):
        # Virtual list: appending is O(1) regardless of count, so no chunking is needed.
        if token != self._populate_token:
            return
        for ch in channels:
            self.displayed.append({"type": "channel", "data": ch})
        self.channel_list.set_virtual_count()

    def _replace_search_results_chunked(
        self,
        entries: List[Dict[str, str]],
        search_token: int,
        populate_token: int,
    ):
        """Install broad search results in yielding, accessibility-safe batches."""
        if len(entries) <= self._SEARCH_LARGE_RESULT_THRESHOLD:
            IPTVClient._replace_displayed(self, entries)
            return

        preview_count = min(self._SEARCH_PREVIEW_COUNT, len(entries))
        IPTVClient._replace_displayed(self, entries[:preview_count])

        def append_batch(offset=preview_count):
            if getattr(self, "_search_token", 0) != search_token:
                return
            if getattr(self, "_populate_token", 0) != populate_token:
                return
            # Pause while the user is interacting (#108, same rule as
            # playlist publication in #107): reschedule and resume from
            # the same offset once interaction settles. Token checks
            # above still drop the batch entirely when superseded.
            _gate = getattr(self, "_work_gate", None)
            if _gate is not None and _gate.interaction_active():
                wx.CallLater(50, append_batch, offset)
                return
            end = min(offset + self._SEARCH_BATCH_SIZE, len(entries))
            self.displayed.extend(entries[offset:end])
            self.channel_list.set_virtual_count()
            if end < len(entries):
                wx.CallLater(1, append_batch, end)

        wx.CallLater(1, append_batch)

    def _replace_displayed(self, entries: List[Dict[str, str]]):
        """Replace the virtual-list model without exposing an invalid row.

        A search result list is a new model, not an append. The native control
        can synchronously ask for item text while its item count changes, so
        ``_VirtualChannelList`` owns the ordering of the model/count update.
        Keep the small fallback for non-GUI test doubles.
        """
        replace_contents = getattr(self.channel_list, "replace_contents", None)
        if callable(replace_contents):
            replace_contents(entries)
        else:
            self.displayed = entries
            self.channel_list.set_virtual_count()

    def _should_run_epg_search(self, query: str, channel_match_count: int) -> bool:
        if not self.config.get("epg_enabled", True):
            return False
        if getattr(self, "current_group", "All Channels") != "All Channels":
            return False
        if self.epg_importing:
            return False
        if getattr(self, "_pending_epg_autostart", False):
            return False
        if getattr(self, "_epg_autostart_timer", None) is not None:
            return False
        if len(query) < self._SEARCH_EPG_MIN_CHARS:
            return False
        if channel_match_count > self._SEARCH_EPG_BROAD_CHANNEL_LIMIT:
            return False
        try:
            path = get_db_path()
            if not os.path.exists(path):
                return False
            conn = sqlite3.connect(f"file:{path}?mode=ro&cache=shared", uri=True, timeout=0.5)
            try:
                return epg_tables_present(conn.cursor())
            finally:
                conn.close()
        except Exception:
            return False

    def _search_channel_rows(self, source_snapshot, txt, playlist_index, search_token, ticket=None):
        """Run one channel search at a time to avoid duplicate large scans.

        One scan holds ``_channel_search_lock`` at a time (#108); a scan
        queued behind it checks its ticket first and exits at once when a
        newer query has superseded it. While scanning, bounded checkpoints
        (every 256 rows, and inside the playlist index) ask the gate
        ticket when one was supplied, so a newer query stops the scan
        cooperatively instead of letting it run to completion.
        """
        search_lock = getattr(self, "_channel_search_lock", None)
        if search_lock is None:
            search_lock = threading.Lock()
            self._channel_search_lock = search_lock

        def is_current():
            if ticket is not None:
                return ticket.checkpoint()
            return getattr(self, "_search_token", 0) == search_token

        with search_lock:
            if not is_current():
                return None
            if playlist_index is not None:
                matching_channels = playlist_index.search(
                    source_snapshot,
                    txt,
                    is_current=is_current,
                )
                if not is_current():
                    return None
            else:
                matching_channels = []
                for index, ch in enumerate(source_snapshot):
                    if index % 256 == 0 and not is_current():
                        return None
                    name = (ch.get("name") or "")
                    if txt and txt not in name.lower():
                        continue
                    matching_channels.append(ch)
            return matching_channels

    def apply_filter(self):
        txt = self.filter_box.GetValue().strip().lower()
        # Remember which focus generation started this search: results that
        # land after the user has re-focused the box are stale for focus
        # purposes and must not steal the caret.
        self._filter_focus_gen_at_search = getattr(self, "_filter_focus_gen", 0)
        if getattr(self, "view_mode", "live") == "vod":
            self._vod_apply_filter(txt)
            return
        self._populate_token += 1
        populate_token = self._populate_token
        # Search generations come from the responsiveness gate (#106);
        # created lazily because partial frames drive this method too.
        # The ticket itself travels into the scan (#108) so its bounded
        # checkpoints ask the gate, not a bare integer comparison.
        _gate = getattr(self, "_work_gate", None)
        if _gate is None:
            _gate = self._work_gate = responsiveness.WorkGate()
        search_ticket = _gate.begin("search")
        self._search_token = search_ticket.generation
        search_token = self._search_token
        source = self._source_for_group(self.current_group)
        LOG.debug("search start: %r group=%s source=%d", txt, self.current_group, len(source))
        self.url_display.SetValue("")

        if not txt:
            # Rebuild current group quickly without blocking the UI
            self.on_group_select()
            return

        # Snapshot on the UI thread so the worker never races a playlist reload
        # mutating the source list in place.
        source_snapshot = list(source)
        get_index = getattr(self, "_get_playlist_index", None)
        playlist_index = get_index() if get_index is not None else None

        def filter_worker():
            # The match loop and entry building over 50k-300k channels run off
            # the UI thread. While an EPG import is writing gigabytes, the disk
            # and page cache are starved enough that this work on the UI thread
            # freezes the interface (and NVDA with it); a worker thread absorbs
            # those stalls while the UI keeps pumping messages.
            matching_channels = IPTVClient._search_channel_rows(
                self,
                source_snapshot, txt, playlist_index, search_token,
                ticket=search_ticket,
            )
            if matching_channels is None:
                LOG.debug("search %r: cancelled stale channel scan", txt)
                return
            matching_channels.sort(key=lambda ch: search_rank(ch.get("name") or "", txt))
            entries = [
                {"type": "channel", "data": ch}
                for ch in matching_channels
            ]

            def apply_results():
                if getattr(self, "_search_token", 0) != search_token:
                    LOG.debug("search %r: dropped stale search token", txt)
                    return
                if getattr(self, "_populate_token", 0) != populate_token:
                    LOG.debug("search %r: dropped, list was repopulated", txt)
                    return
                # Results are installed asynchronously; move focus to the list
                # now or a Tab press from the filter box would appear to do
                # nothing (the caret stays in the search field). Skip when the
                # user has re-focused the box since this search started: that
                # result is stale and stealing focus would interrupt editing.
                # getattr keeps non-GUI test doubles (no HasFocus) working.
                # Replacing search results is different from appending asynchronous
                # EPG rows. Let the virtual list order the old/new model transition
                # so NVDA never observes a stale active child during a SetItemCount
                # shrink.
                IPTVClient._replace_search_results_chunked(
                    self, entries, search_token, populate_token
                )
                # Focus/selection must follow replacement: replace_contents
                # clears active row state even for a one-result search.
                has_focus = getattr(self.filter_box, "HasFocus", None)
                if (
                    callable(has_focus)
                    and has_focus()
                    and getattr(self, "_filter_focus_gen", 0)
                    == getattr(self, "_filter_focus_gen_at_search", -1)
                ):
                    self._focus_after_filter()
                list_has_focus = getattr(self.channel_list, "HasFocus", None)
                if callable(list_has_focus) and list_has_focus() and entries:
                    self.channel_list.SetSelection(0)
                LOG.debug("search %r: %d channel matches", txt, len(matching_channels))
            wx.CallAfter(apply_results)

            # Kick off bounded EPG search only for specific channel-name searches.
            # Do not search programme titles here: a leading-wildcard title query
            # scans large XMLTV databases and causes the first-run CPU spike.
            # wx.CallAfter is FIFO, so the EPG rows queued by epg_search below
            # always land after apply_results has installed the channel rows.
            if getattr(self, "_search_token", 0) != search_token:
                LOG.debug("search %r: cancelled before EPG lookup", txt)
                return
            if not self._should_run_epg_search(txt, len(matching_channels)):
                LOG.debug("search %r: EPG search skipped", txt)
                return
            LOG.debug("search %r: EPG search started (token %d)", txt, search_token)
            epg_search(search_token, populate_token)

        def epg_search(active_search_token, active_populate_token):
            db = None
            try:
                db = EPGDatabase(get_db_path(), readonly=True)
                try:
                    if hasattr(db, "conn"):
                        db.conn.execute("PRAGMA busy_timeout=2000;")
                        db.conn.execute("PRAGMA read_uncommitted=1;")
                except Exception:
                    LOG.debug("IPTVClient.apply_filter.epg_search: ignored exception", exc_info=True)
                results = db.get_channels_with_show(
                    txt,
                    limit=self._SEARCH_EPG_RESULT_LIMIT,
                    include_title_search=False,
                )
            except Exception:
                results = []
            else:
                if results:
                    # Highlighting an EPG row resolves its channel on the GUI
                    # thread; build that lookup's index here, off it.
                    try:
                        self._program_match_index()
                    except Exception:
                        LOG.debug("IPTVClient.apply_filter.epg_search: index warm-up failed", exc_info=True)
            finally:
                try:
                    if db is not None and hasattr(db, "close"):
                        db.close()
                    elif db is not None and hasattr(db, "conn"):
                        db.conn.close()
                except Exception:
                    LOG.debug("IPTVClient.apply_filter.epg_search: ignored exception", exc_info=True)
            def update_ui():
                if getattr(self, "_search_token", 0) != active_search_token:
                    LOG.debug("EPG search %r: dropped stale search token", txt)
                    return
                if getattr(self, "_populate_token", 0) != active_populate_token:
                    LOG.debug("EPG search %r: dropped, list was repopulated", txt)
                    return
                if txt != self.filter_box.GetValue().strip().lower():
                    LOG.debug("EPG search %r: dropped, query changed", txt)
                    return
                added = 0
                for r in results:
                    chan_name = r.get('channel_name') or ""
                    show_name = r.get('show_title') or ""
                    chan_lower = chan_name.lower()
                    show_lower = show_name.lower()
                    if txt and txt not in chan_lower and txt not in show_lower:
                        continue
                    label = f"{r.get('channel_name', '')} - {r.get('show_title', '')} ({self._fmt_time(r.get('start', ''))}–{self._fmt_time(r.get('end', ''))})"
                    self.displayed.append({"type": "epg", "data": r, "label": label})
                    added += 1
                if added:
                    self.channel_list.set_virtual_count()
                # Appending to the end of a virtual list never moves the existing
                # selection, so no Select/Focus/EnsureVisible here: re-firing focus
                # events while the user is typing in the filter box confuses NVDA.
                LOG.debug("EPG search %r: appended %d results", txt, added)
            wx.CallAfter(update_ui)
        threading.Thread(target=filter_worker, daemon=True).start()

    def _refresh_group_ui(self, *, preserve_focus=False):
        focused_control = wx.Window.FindFocus() if preserve_focus and wx.GetApp() else None
        selected_channel_key = None
        channel_list_had_focus = False
        try:
            selected_index = self.channel_list.GetSelection()
            displayed = getattr(self, "displayed", [])
            if 0 <= selected_index < len(displayed):
                row = displayed[selected_index]
                if isinstance(row, dict):
                    selected_channel_key = favorites.channel_key(row.get("data"))
            has_focus = getattr(self.channel_list, "HasFocus", None)
            channel_list_had_focus = bool(has_focus()) if callable(has_focus) else False
        except Exception:
            LOG.debug("IPTVClient._refresh_group_ui: could not capture channel position", exc_info=True)
        scoped_channels = self.scoped_all_channels()
        scoped_groups = self.scoped_channels_by_group()
        self.group_list.Freeze()
        try:
            self.group_list.Clear()
            self.channel_list.Clear()

            if not scoped_channels and IPTVClient._hidden_categories(self) and self.scoped_all_channels(
                    include_hidden=True):
                self.group_list.Append(_("Every category is hidden. Open View, then Choose Categories."))
                self._group_keys = []
                self._maybe_autostart_epg_import()
                return

            if not scoped_channels:
                # The playlist may still be loading. Saying "No channels
                # found." then is the opposite of the truth: the app's own log
                # shows three minutes of it on a 257,000-channel playlist.
                self.group_list.Append(
                    _("Loading playlists...") if getattr(self, "_playlist_loading", False)
                    else _("No channels found."))
                self._group_keys = []
                self._maybe_autostart_epg_import()
                return

            all_label = _("All Channels")
            reserved_keys = {"All Channels", favorites.FAVORITES_GROUP}
            reserved_labels = {all_label, _("Favorites")}

            def category_path(group):
                parts = _AccessibleCategoryTree._path_parts(group)
                if parts[0] in reserved_labels:
                    name = parts[0]
                    parts[0] = ("category", name, f"{name} — {_('Playlist')}")
                return parts

            self.group_list.Append(all_label + f" ({len(scoped_channels)})")
            keys = ["All Channels"]
            favorite_channels = self._favorite_channels()
            if favorite_channels:
                # Second, so it is one Down press from the top of the categories.
                self.group_list.Append(self._favorites_group_label(len(favorite_channels)))
                keys.append(favorites.FAVORITES_GROUP)
            if self.playlist_scope == ALL_PLAYLISTS_SCOPE and self._scoped_sources():
                # Each source gets a top-level provider branch. Its category
                # leaves retain a scope-aware key, so selecting "News" below
                # one provider cannot show the other providers' News channels.
                source_labels = {
                    _source_scope_id(source): self._scope_choice_label(source)
                    for source in self._scoped_sources()
                }
                source_groups: Dict[str, Dict[str, int]] = {}
                for channel in scoped_channels:
                    scope = str(channel.get("playlist-id") or "")
                    group = str(channel.get("group") or "Uncategorized")
                    groups = source_groups.setdefault(scope, {})
                    groups[group] = groups.get(group, 0) + 1

                ordered_scopes = list(source_labels)
                # Retain cached/legacy channels that do not have a source tag;
                # they belong in their own branch instead of disappearing.
                ordered_scopes.extend(scope for scope in source_groups if scope not in source_labels)
                for scope in ordered_scopes:
                    groups = source_groups.get(scope, {})
                    if not groups:
                        continue
                    source_label = source_labels.get(scope, _("Other playlists"))
                    provider_path = ("playlist", scope, source_label)
                    channel_count = sum(groups.values())
                    # "All Channels" leaf first, so every playlist branch opens
                    # with its whole channel list one Enter press away.
                    self.group_list.Append(
                        _("All Channels") + f" ({channel_count})",
                        tree_path=[provider_path, _("All Channels")],
                    )
                    keys.append(("playlist-all", scope))
                    for group in sorted(groups):
                        self.group_list.Append(
                            f"{group} ({groups[group]})",
                            tree_path=[provider_path] + category_path(group),
                        )
                        keys.append(("playlist-group", scope, group))
            else:
                for grp in sorted(scoped_groups):
                    self.group_list.Append(f"{grp} ({len(scoped_groups[grp])})", tree_path=category_path(grp))
                    keys.append(("category", grp) if grp in reserved_keys else grp)
            self._group_keys = keys

            # Restore the selection by key, not by label: the sentinel categories
            # are stored in English and displayed translated (and with a count), so
            # matching on the visible string cannot find them.
            try:
                current_idx = keys.index(self.current_group)
            except ValueError:
                current_idx = 0
            try:
                self.group_list.SetSelection(current_idx)
            except Exception:
                LOG.debug("IPTVClient._refresh_group_ui: ignored exception", exc_info=True)
                self.group_list.SetSelection(0)
        finally:
            try:
                self.group_list.Thaw()
            except Exception:
                LOG.debug("IPTVClient._refresh_group_ui: ignored exception", exc_info=True)
            if focused_control is not None and wx.Window.FindFocus() is not focused_control:
                focused_control.SetFocus()
        
        self.on_group_select(
            selected_channel_key=selected_channel_key,
            preserve_channel_focus=channel_list_had_focus or preserve_focus,
        )
        if focused_control is not None and wx.Window.FindFocus() is not focused_control:
            focused_control.SetFocus()

    # ================================================================== #
    # Video on Demand (movies & series) view
    # ================================================================== #
    def _show_continue_watching(self, _event=None):
        frame = getattr(self, "_internal_player_frame", None)
        if frame is not None:
            frame._save_resume_checkpoint(force=True)
        # All configured sources, independent of the current playlist filter.
        source_generation = self._playlist_load_token
        # Playlist reloads replace these catalogues. Traverse them only when
        # the dialog's worker needs to resolve an entry without a provider locator.
        live, groups, displayed = self.all_channels, self.vod_groups, getattr(self, "displayed", ())
        clients = {pid: client for pid, client in self.provider_clients.items()
                   if isinstance(client, XtreamCodesClient)}

        import recording_library
        folder_config = dict(self.config)
        local_keys = set(playback_resume.normalize(self.config.get('recording_playback_bookmarks')))
        recorder = getattr(self, 'recorder', None)

        def apply_entries(entries, store_key="playback_bookmarks"):
            previous = self.config.get(store_key, {})
            self.config[store_key] = entries
            # A playing item must not silently recreate a deliberately deleted
            # bookmark on its next timer tick. Tracking resumes at the next play.
            if (frame is not None and getattr(frame, '_resume_store', 'playback_bookmarks') == store_key
                    and getattr(frame, "_resume_key", "") in previous
                    and frame._resume_key not in entries):
                frame._resume_key = ""

        def persist_entries(entries, store_key="playback_bookmarks"):
            import options
            # Worker-only durable write, merging the latest disk config under
            # the existing save lock so unrelated settings cannot be reverted.
            with options._SAVE_LOCK:
                config = options.load_config()
                config[store_key] = entries
                if options._save_config_locked(config) is False:
                    raise OSError(_("Could not save playback history changes."))

        def save_entries(entries, store_key="playback_bookmarks"):
            persist_entries(entries, store_key)
            apply_entries(entries, store_key)

        def writing(store_key, active):
            if frame is not None and getattr(frame, '_resume_store', 'playback_bookmarks') == store_key:
                frame._resume_history_write_pending = active

        save_entries.persist = persist_entries
        save_entries.applied = apply_entries
        save_entries.writing = writing

        def resolve(key, entries):
            if key in local_keys:
                active = recorder.pending_output_paths() if recorder else []
                return recording_library.resolve_resume(key, entries, recording_library.folders(folder_config), active)
            def catalogues():
                from itertools import chain
                return chain(live, playback_resume.playable_items(groups),
                             (row["data"] for row in displayed if isinstance(row, dict)
                              and isinstance(row.get("data"), dict)))
            return playback_resume.resolve_current(key, entries, catalogues, clients)

        dialog = ContinueWatchingDialog(self, self.config, save_entries, resolve)
        try:
            if show_modal(dialog) != wx.ID_OK:
                return
            item, saved_key = dialog.item, dialog.saved_key
        finally:
            dialog.Destroy()
        if source_generation != self._playlist_load_token:
            message_box(_("The playlists changed while checking this content. "
                          "Reopen Continue Watching and try again."),
                        _("Continue Watching"), wx.OK | wx.ICON_INFORMATION)
            return
        store_key = 'recording_playback_bookmarks' if item.get('local-recording') else 'playback_bookmarks'
        if saved_key not in playback_resume.normalize(self.config.get(store_key)):
            return
        caster = getattr(self, "caster", None)
        if self.default_player not in {"Built-in Player", "player_Internal", "internal", "Internal"} or (
                caster is not None and caster.is_connected()):
            message_box(_("Saved positions can only be restored in the built-in player. "
                          "Select it and disconnect casting before continuing."),
                        _("Continue Watching"), wx.OK | wx.ICON_INFORMATION)
            return
        self._launch_stream(item["url"], item.get("name"), stream_kind="vod", channel=item)

    def _set_view_mode(self, mode: str):
        """Switch between the live channel view and the VOD view."""
        if mode not in ("live", "vod"):
            return
        if mode == self.view_mode:
            return
        self.view_mode = mode
        self._vod_episode_request = None
        self._sync_view_menu()
        # Leaving a filter behind between modes is confusing; clear it.
        try:
            self.filter_box.ChangeValue("")
        except Exception:
            LOG.debug("IPTVClient._set_view_mode: ignored exception", exc_info=True)
        if mode == "live":
            self._refresh_group_ui()
            return
        # Switching to VOD.
        if self.vod_loaded:
            self._refresh_vod_group_ui()
        else:
            self._load_vod_catalog()

    def _sync_view_menu(self):
        for attr, wanted in (("view_live_item", "live"), ("view_vod_item", "vod")):
            item = getattr(self, attr, None)
            if item is not None:
                try:
                    item.Check(self.view_mode == wanted)
                except Exception:
                    LOG.debug("IPTVClient._sync_view_menu: ignored exception", exc_info=True)

    def _invalidate_vod_catalog(self):
        self._vod_load_token = getattr(self, "_vod_load_token", 0) + 1
        self._vod_episode_request = None
        self.vod_loading = False
        self.vod_loaded = False
        self.vod_groups = {}
        self.vod_group_order = []
        self.vod_current_group = None
        self._vod_series_return_group = None

    def _load_vod_catalog(self, *, supersede: bool = False, preserve_focus: bool = False):
        """Build the VOD catalogue in the background, then show it."""
        if self.vod_loading and not supersede:
            return
        IPTVClient._invalidate_vod_catalog(self)
        self.vod_loading = True
        self._vod_preserve_focus = preserve_focus
        token = self._vod_load_token

        self.group_list.Freeze()
        try:
            self.group_list.Clear()
            self._populate_token = getattr(self, "_populate_token", 0) + 1
            self.displayed = []
            self.channel_list.Clear()
            self.group_list.Append(_("Loading Video on Demand…"))
            self.group_list.SetSelection(0)
        finally:
            try:
                self.group_list.Thaw()
            except Exception:
                LOG.debug("IPTVClient._load_vod_catalog: ignored exception", exc_info=True)
        self.url_display.SetValue("")

        clients = dict(self.provider_clients)
        # Honour the playlist scope: only the selected playlist's VOD entries.
        m3u_channels = [
            ch for ch in self.scoped_all_channels(include_hidden=True)
            if ch.get("provider-type") not in ("xtream", "stalker")
        ]
        scope = self.playlist_scope
        if scope != ALL_PLAYLISTS_SCOPE:
            clients = {
                pid: client for pid, client in clients.items()
                if _client_pid_scope(pid, scope)
            }

        def worker():
            catalogs = []
            try:
                for pid, client in clients.items():
                    if token != self._vod_load_token:
                        return
                    if isinstance(client, XtreamCodesClient):
                        try:
                            catalogs.append(vod.build_xtream_catalog(client, pid))
                        except Exception:
                            continue
                if token != self._vod_load_token:
                    return
                if m3u_channels:
                    try:
                        catalogs.append(vod.categorize_m3u_vod(m3u_channels))
                    except Exception:
                        LOG.debug("IPTVClient._load_vod_catalog.worker: ignored exception", exc_info=True)
                order, groups = vod.merge_catalogs(catalogs)
            except Exception:
                order, groups = [], {}
            wx.CallAfter(self._on_vod_catalog_ready, token, order, groups)

        try:
            threading.Thread(target=worker, daemon=True).start()
        except RuntimeError:
            LOG.exception("Could not start the video catalogue worker")
            self._on_vod_catalog_ready(token, [], {})

    def _on_vod_catalog_ready(self, token: int, order: List[str], groups: Dict[str, List[Dict]]):
        if token != self._vod_load_token or getattr(self, "_closing_application", False):
            return
        self.vod_loading = False
        self.vod_loaded = True
        self.vod_group_order = order
        self.vod_groups = groups
        if self.view_mode != "vod":
            return
        focus = wx.Window.FindFocus() if getattr(self, "_vod_preserve_focus", False) else None
        self._refresh_vod_group_ui()
        if _window_alive(focus) and wx.Window.FindFocus() is not focus:
            focus.SetFocus()

    def _refresh_vod_group_ui(self):
        self._vod_episode_request = None
        self.vod_current_group = None
        self._vod_series_return_group = None
        self.group_list.Freeze()
        try:
            self.group_list.Clear()
            self.channel_list.Clear()
            self._vod_keys = []
            if not self.vod_group_order:
                self.group_list.Append(_("No Video on Demand content found."))
                self.group_list.SetSelection(0)
                self.url_display.SetValue("")
                # An empty list is silent to a screen-reader user: say it.
                self._speak(_("No Video on Demand content found."))
                return
            hidden = IPTVClient._hidden_categories(self)
            shown = [label for label in self.vod_group_order
                     if (viewing_tools.VOD_SCOPE, label) not in hidden]
            if len(self.vod_group_order) > 1:
                shown.insert(0, viewing_tools.ALL_VOD)
            self._vod_keys = shown
            if self._vod_items(favorites.FAVORITES_GROUP):
                shown.insert(int(len(self.vod_group_order) > 1), favorites.FAVORITES_GROUP)
            for label in shown:
                count = len(self._vod_items(label))
                if label == favorites.FAVORITES_GROUP:
                    self.group_list.Append(self._favorites_group_label(count))
                elif label == viewing_tools.ALL_VOD:
                    # A path of its own: "/" and ">" in a translation must not make branches.
                    text = _("All Movies and Series")
                    self.group_list.Append(f"{text} ({count})", tree_path=[("all", text)])
                else:
                    self.group_list.Append(f"{label} ({count})")
            self.group_list.SetSelection(0)
        finally:
            try:
                self.group_list.Thaw()
            except Exception:
                LOG.debug("IPTVClient._refresh_vod_group_ui: ignored exception", exc_info=True)
        if self._vod_keys:
            self.on_group_select()

    def _vod_items(self, key) -> List[Dict]:
        """The rows of one Video on Demand category, sentinels included."""
        if key in (viewing_tools.ALL_VOD, favorites.FAVORITES_GROUP):
            hidden = IPTVClient._hidden_categories(self) if key == viewing_tools.ALL_VOD else ()
            items = [item for label in self.vod_group_order
                     if (viewing_tools.VOD_SCOPE, label) not in hidden
                     for item in self.vod_groups.get(label, [])]
            return items if key == viewing_tools.ALL_VOD else favorites.filter_channels(
                items, self._favorite_key_set)
        return self.vod_groups.get(key, [])

    def _vod_on_group_select(self):
        sel = self.group_list.GetSelection()
        if sel == wx.NOT_FOUND or sel >= len(self._vod_keys):
            return
        label = self._vod_keys[sel]
        self.vod_current_group = label
        self._vod_series_return_group = None
        self._vod_show_items(self._vod_items(label))

    def _vod_show_items(self, items: List[Dict]):
        """Render a category listing: movies play directly, series drill in."""
        self._vod_episode_request = None
        aliases = {_source_scope_id(src): self._scope_choice_label(src) for src in self._scoped_sources()}
        displayed = []
        items = IPTVClient._in_chosen_order(self, items)
        for item, label in zip(items, favorites.history_labels(items, aliases)):
            if item.get("kind") == vod.KIND_SERIES:
                displayed.append({"type": "vod_series", "data": item,
                                  "plain": label, "label": self._decorate_channel_label(label, item)})
            else:
                row = {"type": "channel", "data": item}
                if label != item.get("name"):
                    row["plain"] = label
                    row["label"] = self._decorate_channel_label(label, item)
                displayed.append(row)
        self._populate_token += 1
        IPTVClient._replace_displayed(self, displayed)
        if displayed:
            self.channel_list.SetSelection(0)
            if self.IsShown() and not self.IsIconized():
                self.channel_list.SetFocus()
            self.on_highlight()
        else:
            self.url_display.SetValue("")

    def _vod_open_series(self, series: Dict):
        """Drill into a series: list its episodes (in order) with a Back entry."""
        request = self._vod_episode_request = object()
        self._vod_series_return_group = self.vod_current_group
        name = series.get("name", "")
        # M3U series carry their episodes inline; Xtream series load lazily.
        inline = series.get("episodes")
        if inline is not None:
            self._vod_show_episodes(name, inline)
            return

        client = self.provider_clients.get(series.get("provider-id"))
        series_id = series.get("series_id")
        if not isinstance(client, XtreamCodesClient) or series_id is None:
            message_box(_("Could not load episodes for this series."),
                          _("Video on Demand"), wx.OK | wx.ICON_WARNING)
            return

        # Show a placeholder while episodes are fetched.
        self._populate_token += 1
        IPTVClient._replace_displayed(self, [
            {"type": "vod_back", "label": _("◄ Back")},
            {"type": "vod_info", "label": _("Loading episodes…")},
        ])
        self.channel_list.SetSelection(0)
        self.url_display.SetValue("")

        def worker():
            if request is not self._vod_episode_request:
                return
            try:
                episodes = vod.xtream_series_episodes(client, series_id, series.get("provider-id"), strict=True)
            except Exception as error:
                wx.CallAfter(self._on_series_episodes_ready, request, name, [], error)
            else:
                wx.CallAfter(self._on_series_episodes_ready, request, name, episodes)

        try:
            threading.Thread(target=worker, daemon=True).start()
        except RuntimeError as error:
            self._on_series_episodes_ready(request, name, [], error)

    def _on_series_episodes_ready(self, request, name: str, episodes: List[Dict], error=None):
        if (request is not self._vod_episode_request or self.view_mode != "vod"
                or getattr(self, "_closing_application", False)):
            return
        self._vod_episode_request = None
        if error is not None:
            self._vod_go_back()
            message_box(_("Could not load episodes:\n{error}").format(error=error),
                        _("Video on Demand"), wx.OK | wx.ICON_ERROR)
            return
        self._vod_show_episodes(name, episodes)

    def _vod_show_episodes(self, name: str, episodes: List[Dict]):
        self._vod_episode_queue = list(episodes)
        displayed = [{"type": "vod_back", "label": _("◄ Back")}]
        for ep in episodes:
            displayed.append({"type": "channel", "data": ep})
        self._populate_token += 1
        IPTVClient._replace_displayed(self, displayed)
        if not episodes:
            self.channel_list.SetSelection(0)
            self.url_display.SetValue(_("No episodes found for this series."))
            return
        # Select the first episode (not the Back row) so playback is one keypress away.
        self.channel_list.SetSelection(1)
        if self.IsShown() and not self.IsIconized():
            self.channel_list.SetFocus()
        self.on_highlight()

    def _vod_go_back(self):
        label = self._vod_series_return_group or self.vod_current_group
        self._vod_series_return_group = None
        if label and (label in self.vod_groups or label in self._vod_keys):
            self.vod_current_group = label
            self._vod_show_items(self._vod_items(label))
        else:
            self._refresh_vod_group_ui()

    def _vod_apply_filter(self, txt: str):
        """Substring-filter the current VOD category by item name."""
        if not self.vod_current_group:
            return
        items = self._vod_items(self.vod_current_group)
        if not txt:
            self._vod_show_items(items)
            return
        needle = txt.lower()
        filtered = [it for it in items if needle in (it.get("name", "").lower())]
        self._vod_show_items(filtered)

    def reload_epg_sources(self):
        base = list(self.config.get("epgs", []))
        extra = list(getattr(self, "provider_epg_sources", []))
        if self.config.get("use_playlist_epg", True):
            extra += getattr(self, "playlist_epg_sources", [])
        # Compare stripped text, so a playlist naming the guide the user
        # already added (Dispatcharr's x-tvg-url is that same xmltv.php)
        # never imports it twice.
        def key(epg):
            return epg.strip() if isinstance(epg, str) else repr(epg)

        seen = {key(epg) for epg in base}
        for epg in extra:
            if key(epg) not in seen:
                seen.add(key(epg))
                base.append(epg)
        self.epg_sources = base

    def _hash_epg_sources(self, sources: List[str]) -> str:
        normalized = []
        shifts = getattr(self, "config", {}).get("epg_time_shifts")
        for src in sources:
            if isinstance(src, str):
                normalized.append(src.strip())
                shift = viewing_tools.guide_shift(shifts, source_name_key(src))
                if shift:
                    # Moving a guide's times has to bring it in again.
                    normalized.append(f"{src.strip()}@{shift}")
            else:
                try:
                    normalized.append(json.dumps(src, sort_keys=True))
                except Exception:
                    normalized.append(str(src))
        normalized.sort()
        payload = "|".join(normalized).encode("utf-8", "ignore")
        return hashlib.sha1(payload).hexdigest()

    def _get_epg_auto_interval_seconds(self) -> float:
        raw = self.config.get("epg_auto_import_interval_hours", 6.0)
        try:
            hours = float(raw)
        except Exception:
            hours = 6.0
        seconds = hours * 3600.0
        return max(0.0, seconds) if math.isfinite(seconds) else 6 * 3600.0

    def _epg_import_interval_elapsed(self, interval: float) -> bool:
        try:
            last_import = float(self.config.get("epg_last_import_epoch", 0) or 0)
        except (TypeError, ValueError, OverflowError):
            return True
        now = time.time()
        return (not math.isfinite(last_import) or last_import <= 0
                or last_import > now + 300 or now - last_import >= interval)

    def _refresh_epg_when_due(self):
        """Check the clock from the existing minute timer, even in the tray."""
        if (getattr(self, "_closing_application", False) or not self.config.get("epg_enabled", True)
                or not self.epg_sources or self.epg_importing
                or getattr(self, "_playlist_loading", False)
                or getattr(self, "_pending_epg_autostart", False) or self._epg_autostart_timer is not None):
            return
        incomplete = getattr(self, "_epg_incomplete_attempt", None)
        if incomplete and incomplete[0] == self._hash_epg_sources(self.epg_sources):
            due = time.monotonic() >= incomplete[1]
        else:
            # A zero interval already forces an import at playlist startup.
            # It must not turn the minute timer into a continuous reimport.
            interval = self._get_epg_auto_interval_seconds()
            due = interval > 0 and self._epg_import_interval_elapsed(interval)
        if due:
            self.start_epg_import_background()

    def _epg_guide_is_usable(self) -> bool:
        """Check the guide on a worker, reusing a positive result until it expires."""
        path = get_db_path()

        def stamp(file_path):
            stat = os.stat(file_path)
            return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns)

        try:
            database = stamp(path)
            try:
                wal = stamp(path + "-wal")
            except FileNotFoundError:
                wal = None
        except OSError:
            return False
        fingerprint = (path, database, wal)
        now = datetime.datetime.now(datetime.timezone.utc)
        cached = getattr(self, "_epg_guide_usable_cache", None)
        if cached and cached[0] == fingerprint and now < cached[1]:
            return True
        usable_until = epg_database_usable_until(path, now)
        self._epg_guide_usable_cache = (fingerprint, usable_until) if usable_until is not None else None
        return usable_until is not None and datetime.datetime.now(datetime.timezone.utc) < usable_until

    def _should_auto_import_epg(self, sources: List[str]) -> bool:
        current_hash = self._hash_epg_sources(sources)
        incomplete = getattr(self, "_epg_incomplete_attempt", None)
        if incomplete and incomplete[0] == current_hash:
            return time.monotonic() >= incomplete[1]
        interval = self._get_epg_auto_interval_seconds()
        if interval <= 0:
            return True
        try:
            last_hash = self.config.get("epg_last_sources_hash", "")
        except Exception:
            last_hash = ""
        if current_hash and current_hash != last_hash:
            return True
        return self._epg_import_interval_elapsed(interval) or not self._epg_guide_is_usable()

    def _cancel_epg_autostart_timer(self):
        if self._epg_autostart_timer:
            try:
                self._epg_autostart_timer.Stop()
            except Exception:
                LOG.debug("IPTVClient._cancel_epg_autostart_timer: ignored exception", exc_info=True)
            self._epg_autostart_timer = None

    def _schedule_epg_autostart(self, token: int, delay_ms: int = 5000):
        def _fire():
            if token != self._playlist_load_token:
                return
            self._epg_autostart_timer = None
            self.start_epg_import_background()
        self._cancel_epg_autostart_timer()
        self._epg_autostart_timer = wx.CallLater(delay_ms, _fire)

    def _maybe_autostart_epg_import(self):
        if not self._pending_epg_autostart:
            return
        if self._pending_epg_autostart_token != self._playlist_load_token:
            return
        self._pending_epg_autostart = False
        self._schedule_epg_autostart(self._pending_epg_autostart_token)

    def start_epg_import_background(self, *, force: bool = False, notify: bool = False):
        """Kick off an EPG import on a worker thread.

        Returns True when a worker accepted the request. Automatic requests
        check guide freshness on that worker before importing. ``notify`` asks for a
        message box when it finishes - only the hand-started import from the
        File menu sets it, so the periodic automatic refresh stays quiet.
        """
        if getattr(self, "_closing_application", False):
            return False
        sources = list(self.epg_sources)
        if not sources or not self.config.get("epg_enabled", True):
            return False
        if self.epg_importing:
            return False
        self.epg_importing = True
        self._epg_import_notify = bool(notify)
        # The list this import really reads; the live list can change while it
        # runs (a playlist refresh discovering a guide).
        self._epg_import_sources = list(sources)

        def finish_without_import():
            self.epg_importing = False
            self._epg_import_notify = False
            self._epg_import_sources = None
            if (not getattr(self, "_closing_application", False)
                    and self._hash_epg_sources(self.epg_sources) != self._hash_epg_sources(sources)):
                self.start_epg_import_background()

        def do_import():
            _lower_current_thread_priority()
            try:
                do_update = force or self._should_auto_import_epg(sources)
            except Exception:
                LOG.exception("Could not check EPG freshness")
                do_update = False
            if (not do_update or getattr(self, "_closing_application", False)
                    or not self.config.get("epg_enabled", True)
                    or (not force and self._hash_epg_sources(self.epg_sources) != self._hash_epg_sources(sources))):
                wx.CallAfter(finish_without_import)
                return
            loaded = 0
            try:
                db = EPGDatabase(get_db_path(), for_threading=True)
                try:
                    db.guide_shifts = self.config.get("epg_time_shifts")
                    loaded = db.import_epg_xml(sources)
                finally:
                    db.close()
            except Exception:
                LOG.debug("IPTVClient.start_epg_import_background.do_import: ignored exception", exc_info=True)
            finally:
                wx.CallAfter(self.finish_import_background, loaded >= len(sources), loaded)
        try:
            threading.Thread(target=do_import, daemon=True).start()
        except RuntimeError:
            LOG.exception("Could not start the EPG import worker")
            self.finish_import_background(False)
        return True

    def finish_import_background(self, success: bool = False, loaded: int = 0):
        self.epg_importing = False
        if getattr(self, "_closing_application", False):
            return
        notify = self._epg_import_notify
        self._epg_import_notify = False
        # Clear match cache as IDs/channels may have changed in the DB
        with self._epg_match_lock:
            self._epg_match_cache.clear()
        imported = list(getattr(self, "_epg_import_sources", None) or self.epg_sources)
        self._epg_import_sources = None
        imported_hash = self._hash_epg_sources(imported)
        # A partial import updates usable data but cannot extend guide freshness.
        self._epg_incomplete_attempt = None if success else (imported_hash, time.monotonic() + 300)
        if success or loaded:
            try:
                if success:
                    self.config["epg_last_import_epoch"] = int(time.time())
                    self.config["epg_last_sources_hash"] = imported_hash
                    save_config(self.config)
                self._ensure_dvr_scheduler(start=True).request_series_scan()
                if self.config.get("notify_recording_guide_changes") is True:
                    from recording_edits_ui import review_guide_changes
                    wx.CallAfter(review_guide_changes, self, self, lambda: None, notify_only=True)
                if self.config.get("notify_reminder_guide_changes") is True:
                    from planning_ui import review_reminder_times
                    wx.CallAfter(review_reminder_times, self)
                scan_searches = getattr(self, '_scan_saved_searches', None)
                if callable(scan_searches):
                    self._invalidate_saved_searches()
                    wx.CallAfter(scan_searches)
            except Exception:
                LOG.debug("IPTVClient.finish_import_background: ignored exception", exc_info=True)
        if self._hash_epg_sources(self.epg_sources) != imported_hash:
            # Sources changed mid-import, and the import requested for them was
            # refused because this one was running. Run it now; it reads the
            # current list, so this cannot repeat unless the list changes again.
            wx.CallAfter(self.start_epg_import_background)
        # The rows read the on-air programme, so refresh the bulk labels now
        # that new EPG data may have arrived. Forced: the 30 s throttle would
        # swallow the refresh and the rows would keep showing the programme
        # from before the import.
        threading.Thread(target=self._refresh_now_playing_labels, args=(True,), daemon=True).start()
        self.on_highlight()
        if notify:
            # Reported last, so the guide is already reloaded behind the box.
            self._report_epg_import_finished(success, loaded, len(imported))

    def _report_epg_import_finished(self, success: bool, loaded: int = 0, total: int = 0) -> None:
        """Tell the user how the import they started by hand turned out.

        An import runs for anything from seconds to the better part of an hour
        with no window of its own, so without this the only way to know it had
        ended was to go looking for new programme data.
        """
        if success:
            self._show_or_queue_message_box(
                _("The EPG import has finished. The programme guide is up to date."),
                _("Import Complete"), wx.OK | wx.ICON_INFORMATION)
            return
        if loaded:
            caption = _("Partial EPG Import")
            message = _("The EPG import loaded {loaded} of {total} sources. The programme guide may be incomplete.")
            message = message.format(loaded=loaded, total=total)
        else:
            caption = _("Import Failed")
            message = _("The EPG import did not finish. The programme guide may be incomplete or unchanged.")
        retry = _("Check that the EPG sources in File > EPG Manager are reachable, then try again.")
        self._show_or_queue_message_box(f"{message}\n\n{retry}", caption, wx.OK | wx.ICON_WARNING)


    def show_manager(self, _):
        dlg = PlaylistManagerDialog(self, self.playlist_sources, self.config.get("playlist_names"),
                                    on_refresh=self._refresh_playlist_sources)
        if dlg.ShowModal() == wx.ID_OK:
            self.playlist_sources = dlg.GetResult()
            self.config["playlists"] = self.playlist_sources
            self.config["playlist_names"] = dlg.GetNames()
            moved = {}
            for old, new in dlg.edited_sources:
                old, new = _source_scope_id(old), _source_scope_id(new)
                moved = {**{key: new if value == old else value for key, value in moved.items()}, old: new}
            if moved:
                # A playlist keeps its hidden categories when its address is corrected.
                self.config["hidden_categories"] = sorted(
                    [moved.get(scope, scope), group]
                    for scope, group in viewing_tools.normalize_hidden(self.config.get("hidden_categories")))
                self.playlist_scope = moved.get(self.playlist_scope, self.playlist_scope)
                self.config["playlist_scope"] = self.playlist_scope
            self._fill_playlist_scope_combo()
            save_config(self.config)
            self.start_playlist_load() # Reload everything after changes
        dlg.Destroy()

    def _refresh_playlist_sources(self, sources, label) -> None:
        """Playlist Manager > Refresh: fetch these playlists again.

        ``label`` names the one highlighted playlist; None means all of them
        (Ctrl+A first), which is the same full reload the timer does.
        """
        if any(src not in self.playlist_sources for src in sources):
            self._speak(_("Choose OK to save the new playlist, then refresh it."))
            return
        for src in sources:
            if isinstance(src, str) and src.startswith(("http://", "https://")):
                # Otherwise a copy downloaded in the last 15 minutes is reused.
                try:
                    os.remove(get_cache_path_for_url(src))
                except OSError:
                    LOG.debug("IPTVClient._refresh_playlist_sources: no cached copy to drop", exc_info=True)
        if label is None:
            self._announce_playlists_refreshed = _("All playlists refreshed.")
            self._announce_playlists_refresh_failed = _("Playlist refresh failed: {name}").format(
                name=_("All playlists"))
            self._speak(_("Refreshing all playlists..."))
            self.start_playlist_load()
        else:
            self._announce_playlists_refreshed = _("Playlist refreshed: {name}").format(name=label)
            self._announce_playlists_refresh_failed = _("Playlist refresh failed: {name}").format(name=label)
            self._speak(_("Refreshing playlist: {name}").format(name=label))
            self.start_playlist_load(only=list(sources))

    def show_epg_manager(self, _):
        # Edit only the user's own sources. self.epg_sources also holds the
        # guides providers and playlist headers discovered; handing those to
        # the dialog saved them into "epgs" on OK, so they stayed after their
        # provider was removed or the playlist checkbox was turned off.
        dlg = EPGManagerDialog(self, list(self.config.get("epgs", [])), self.config.get("epg_names"),
                               use_playlist_epg=bool(self.config.get("use_playlist_epg", True)))
        try:
            if dlg.ShowModal() == wx.ID_OK:
                self.config["epgs"] = dlg.GetResult()
                shifts = self.config.get("epg_time_shifts")
                if dlg.edited_sources and isinstance(shifts, dict):
                    # A guide keeps its time shift when its address is corrected.
                    shifts = dict(shifts)
                    for old, new in dlg.edited_sources:
                        if source_name_key(old) in shifts:
                            shifts[source_name_key(new)] = shifts.pop(source_name_key(old))
                    self.config["epg_time_shifts"] = shifts
                self.config["epg_names"] = dlg.GetNames()
                self.config["use_playlist_epg"] = dlg.GetUsePlaylistEpg()
                save_config(self.config)
                self.reload_epg_sources()
                wx.CallLater(1000, lambda: self.start_epg_import_background(force=True)) # Start import after dialog closes
        finally:
            # A save that raised used to leave the dialog allocated and
            # parent-owned.
            dlg.Destroy()

    def show_account_info(self, _event):
        """Show subscription status for configured and autodetected accounts."""
        # Discovery walks every loaded channel URL to autodetect accounts that
        # were never added through the Xtream dialog, so keep it off the UI thread.
        sources = list(self.playlist_sources or [])
        channels = self.all_channels
        generation = getattr(self, "_playlist_load_token", 0)

        def worker():
            # Account discovery scans every loaded channel URL. Keep that
            # optional lookup from competing with interactive browsing.
            _lower_current_thread_priority()
            error = None
            accounts = []
            try:
                accounts = account_info.discover_accounts(sources, channels)
            except Exception as e:
                error = str(e)
                LOG.debug("show_account_info: discovery failed", exc_info=True)
            def present_if_current():
                if (self.all_channels is not channels
                        or getattr(self, "_playlist_load_token", 0) != generation):
                    LOG.debug("show_account_info: dropped stale discovery result")
                    return
                self._present_account_info(accounts, error)

            wx.CallAfter(present_if_current)

        threading.Thread(target=worker, daemon=True).start()

    def _present_account_info(self, accounts, error):
        if error is not None:
            message_box(
                _("Could not look for provider accounts: {error}").format(error=error),
                _("Error"), wx.OK | wx.ICON_ERROR)
            return
        if not accounts:
            message_box(
                _("No provider accounts were found.\n\n"
                  "Xtream Codes and Stalker Portal accounts added in the Playlist Manager "
                  "are listed here, along with any account detected from a playlist or "
                  "stream URL."),
                _("No Accounts"), wx.OK | wx.ICON_INFORMATION)
            return
        dlg = AccountInfoDialog(self, accounts)
        dlg.ShowModal()
        dlg.Destroy()

    def import_epg(self, _event):
        if self.epg_importing:
            message_box(_("EPG import is already in progress."), _("In Progress"), wx.OK | wx.ICON_INFORMATION)
            return

        if not self.epg_sources:
            message_box(_("No EPG sources configured. Please add one in File > EPG Manager."), _("No Sources"), wx.OK | wx.ICON_WARNING)
            return

        if not self.config.get("epg_enabled", True):
            message_box(_("EPG is not enabled."), _("EPG Not Available"), wx.OK | wx.ICON_WARNING)
            return

        # Start first, announce second: the announcement promises a completion
        # message, so it must not be shown for an import that never began.
        if not self.start_epg_import_background(force=True, notify=True):
            message_box(_("The EPG import could not be started."), _("Import Failed"),
                        wx.OK | wx.ICON_WARNING)
            return

        message_box(
            _("EPG import will start in the background. You can keep using the "
              "app; a message will tell you when the import has finished."),
            _("Import Started"), wx.OK | wx.ICON_INFORMATION)

    def show_whats_on_now(self, _event):
        """Show dialog with all currently airing programs."""
        if not self.config.get("epg_enabled", True):
            message_box(_("EPG is not enabled."), _("EPG Not Available"), wx.OK | wx.ICON_WARNING)
            return

        # Fetching every currently-airing programme can touch a lot of rows on a large EPG,
        # so do the DB work on a background thread and present the dialog when it's ready.
        def worker():
            error = None
            programs = []
            try:
                db = EPGDatabase(get_db_path(), readonly=True)
                try:
                    programs = db.get_all_now_playing()
                finally:
                    db.close()
            except Exception as e:
                error = e
            # Playing or scheduling a programme resolves its channel on the
            # GUI thread; build that lookup's index here, off it.
            try:
                self._program_match_index()
            except Exception:
                LOG.debug("IPTVClient.show_whats_on_now: index warm-up failed", exc_info=True)
            wx.CallAfter(self._present_whats_on_now, programs, error)

        threading.Thread(target=worker, daemon=True).start()

    def _present_whats_on_now(self, programs, error):
        if error is not None:
            message_box(_("Failed to fetch EPG data: {error}").format(error=error), _("Error"), wx.OK | wx.ICON_ERROR)
            return
        if not programs:
            message_box(_("No programs are currently airing, or EPG data has not been imported yet."), _("No Data"), wx.OK | wx.ICON_INFORMATION)
            return

        dlg = WhatsOnNowDialog(self, programs, schedule_callback=self._schedule_epg_program_recording,
                                reminder_callback=getattr(self, "_set_epg_reminder", None))
        try:
            if dlg.ShowModal() == wx.ID_OK:
                selection = dlg.get_selection()
                if selection:
                    self._play_from_whats_on_now(selection)
        finally:
            dlg.Destroy()
    
    def _play_from_whats_on_now(self, program: Dict[str, str]):
        """Find and play the channel matching the selected program."""
        channel_name = program.get("channel_name", "")
        channel_id = program.get("channel_id", "")
        
        if not channel_name and not channel_id:
            message_box(_("Could not identify the channel."), _("Error"), wx.OK | wx.ICON_ERROR)
            return

        matching_channel = self._find_matching_channel_for_program(program)
        if not matching_channel:
            message_box(_("Could not find channel '{channel}' in your playlist.").format(channel=channel_name), _("Channel Not Found"), wx.OK | wx.ICON_WARNING)
            return

        # Find and select the channel in the currently displayed list
        for idx, item in enumerate(self.displayed):
            if item.get("type") == "channel":
                ch = item.get("data", {})
                if ch is matching_channel or (programme_reminders.playable(ch) and programme_reminders.playable(matching_channel)
                        and programme_reminders.media_identity(ch) == programme_reminders.media_identity(matching_channel)):
                    self.channel_list.SetSelection(idx)
                    # Use CallAfter to ensure UI updates before play
                    wx.CallAfter(self.play_selected)
                    return
        
        # Channel exists but not in current filter - switch to All Channels and try again
        self.group_list.SetSelection(0)  # "All Channels" is first
        self.on_group_select()
        wx.CallLater(100, lambda: self._select_and_play_channel(matching_channel))
    
    def _select_and_play_channel(self, channel: Dict[str, str]):
        """Helper to select and play a channel after group switch."""
        for idx, item in enumerate(self.displayed):
            if item.get("type") == "channel":
                ch = item.get("data", {})
                if ch is channel or (programme_reminders.playable(ch) and programme_reminders.playable(channel)
                        and programme_reminders.media_identity(ch) == programme_reminders.media_identity(channel)):
                    self.channel_list.SetSelection(idx)
                    wx.CallAfter(self.play_selected)
                    return


    def on_group_select(
        self,
        selected_channel_key: Optional[str] = None,
        preserve_channel_focus: bool = False,
    ):
        if getattr(self, "view_mode", "live") == "vod":
            self._vod_on_group_select()
            return
        sel = self.group_list.GetSelection()
        if sel == wx.NOT_FOUND:
            return
        all_label = _("All Channels")
        label = self.group_list.GetString(sel) if sel != wx.NOT_FOUND else all_label
        # Prefer the parallel key list so group names containing " (" are not
        # truncated by label round-tripping; fall back to the label only when
        # the key list is out of sync.
        if 0 <= sel < len(self._group_keys):
            grp = self._group_keys[sel]
        elif label.startswith(all_label) or label.startswith("All Channels"):
            grp = "All Channels"
        else:
            grp = label.split(" (", 1)[0]
        self.current_group = grp

        source = IPTVClient._in_chosen_order(self, self._source_for_group(grp))
        self._populate_channel_list_chunked(
            source,
            selected_channel_key=selected_channel_key,
            preserve_channel_focus=preserve_channel_focus,
        )

    def _populate_channel_list_chunked(
        self,
        source: List[Dict[str, str]],
        selected_channel_key: Optional[str] = None,
        preserve_channel_focus: bool = False,
    ):
        self._populate_token += 1
        populate_token = self._populate_token
        # Playlist publication works in the gate's playlist lane (#107):
        # a newer populate supersedes this ticket, and its batches pause
        # while the user is interacting instead of competing with input.
        # Reached by getattr like the search flow (#106): tests call this
        # method unbound on partial namespaces where __init__ never ran.
        gate = getattr(self, "_work_gate", None)
        if gate is None:
            gate = self._work_gate = responsiveness.WorkGate()
        ticket = gate.begin("playlist")

        entries = [
            {"type": "channel", "data": ch}
            for ch in source
        ]
        if len(entries) <= self._PLAYLIST_LARGE_DISPLAY_THRESHOLD:
            IPTVClient._replace_displayed(self, entries)
            batches = None
        else:
            preview_count = self._PLAYLIST_DISPLAY_BATCH_SIZE
            IPTVClient._replace_displayed(self, entries[:preview_count])
            batches = entries

        if not source:
            self.url_display.SetValue("")
            self._maybe_autostart_epg_import()
            return

        selected_index = None
        if selected_channel_key:
            selected_index = next(
                (
                    index
                    for index, channel in enumerate(source)
                    if favorites.channel_key(channel) == selected_channel_key
                ),
                None,
            )
        selected_in_current_model = (
            selected_index is not None
            and (batches is None or selected_index < self._PLAYLIST_DISPLAY_BATCH_SIZE)
        )
        if selected_in_current_model and preserve_channel_focus:
            self.channel_list.SetSelection(selected_index)
        elif not (selected_index is not None and preserve_channel_focus and batches is not None):
            self.channel_list.SetSelection(0)
            # Only set focus if window is visible (avoid stealing focus from tray).
            if not preserve_channel_focus and self.IsShown() and not self.IsIconized():
                self.channel_list.SetFocus()
        # A selected identity in a later batch deliberately has no native
        # selection until that batch exists; the callback below restores it.
        self.on_highlight()
        self._maybe_autostart_epg_import()

        if batches is not None:
            def append_batch(offset=self._PLAYLIST_DISPLAY_BATCH_SIZE):
                if populate_token != getattr(self, "_populate_token", 0):
                    return
                if not ticket.checkpoint():
                    # Superseded by a newer publication: stop without
                    # touching the visible list, selection or focus.
                    return
                if gate.should_yield(ticket):
                    # The user is typing or navigating right now; pause
                    # publication and check again shortly. The ticket
                    # stays current, so this resumes where it stopped
                    # once interaction settles.
                    wx.CallLater(50, append_batch, offset)
                    return
                end = min(offset + self._PLAYLIST_DISPLAY_BATCH_SIZE, len(batches))
                self.displayed.extend(batches[offset:end])
                self.channel_list.set_virtual_count()
                if end < len(batches):
                    wx.CallLater(1, append_batch, end)
                elif selected_index is not None and preserve_channel_focus:
                    self.channel_list.SetSelection(selected_index)
                    self.on_highlight()

            wx.CallLater(1, append_batch)












    def _build_generic_catchup_url(self, channel: Dict[str, str], start_dt: datetime.datetime, end_dt: datetime.datetime) -> str:
        # Explicit metadata wins. If it is absent, known providers may expose
        # the equivalent information through their legacy timeshift attribute.
        source = channel.get("catchup-source") or _implicit_catchup_source(channel)
        if not source:
            if str(channel.get("catchup") or "").strip().lower() != "xc":
                return ""
            return _xtream_timeshift_url(channel, start_dt, end_dt)

        offset_hours = channel.get("catchup-offset")

        # Absolute archive templates stand alone; relative templates append
        # to the live URL (e.g. teleelevidenie's "?utc=${start}").
        expanded = _expand_catchup_template(
            source, start_dt, end_dt, offset_hours, channel.get("catchup-timezone", ""))
        if expanded is not None:
            if expanded.lower().startswith(("http://", "https://")):
                url = expanded
            else:
                base = (channel.get("url") or "").split("|")[0].rstrip()
                if "?" in base and expanded.startswith("?"):
                    expanded = "&" + expanded[1:]
                url = base + expanded
            ua = channel.get("http-user-agent")
            if ua and "|" not in url:
                url = f"{url}|User-Agent={urllib.parse.quote(ua)}"
            return url

        # Path style (?utc=/ catchup="xc"): rebuild <base>/<start>/<duration>/.
        stream_id = channel.get("stream-id") or self._extract_stream_id(channel.get("url", ""))
        if not stream_id:
            return ""

        src = source.rstrip('/')
        if not src:
            return ""
        last_segment = src.rsplit('/', 1)[-1]
        if not last_segment.isdigit():
            src = f"{src}/{stream_id}"

        catchup_tz = channel.get("catchup-timezone", "")
        start_local = _catchup_wall_clock(start_dt, catchup_tz)
        end_local = _catchup_wall_clock(end_dt, catchup_tz)
        start_local, _end_local = _shift_catchup_window(start_local, end_local, offset_hours)

        # Compute duration from the UTC instants (DST-safe); the offset shifts start and end
        # equally, so it doesn't affect duration. start_token still uses adjusted local time.
        duration = max(1, int((end_dt - start_dt).total_seconds() // 60))
        start_token = start_local.strftime("%Y-%m-%d:%H-%M")
        ctype = (channel.get("catchup-type") or channel.get("catchup") or "xc").lower()
        if ctype in {"", "xc", "default", "catchup"}:
            url = f"{src}/{start_token}/{duration}/"
        elif ctype == "flussonic":
            archive_stamp = start_local.strftime("%Y%m%d%H%M%S")
            url = f"{src}/{archive_stamp}-{duration}.m3u8"
        else:
            url = f"{src}/{start_token}/{duration}/"

        ua = channel.get("http-user-agent")
        if ua:
            if "|" in url:
                url = f"{url}&User-Agent={urllib.parse.quote(ua)}"
            else:
                url = f"{url}|User-Agent={urllib.parse.quote(ua)}"
        return url

    def play_selected(self, *, show_internal_player: Optional[bool] = None):
        i = self.channel_list.GetSelection()
        if not (0 <= i < len(self.displayed)):
            return
        item = self.displayed[i]

        # VOD navigation rows: activating them browses rather than plays.
        if item["type"] == "vod_series":
            self._vod_open_series(item["data"])
            return
        if item["type"] == "vod_back":
            self._vod_go_back()
            return
        if item["type"] == "vod_info":
            return

        channel = None
        show = None
        if item["type"] == "channel":
            channel = item["data"]
        elif item["type"] == "epg":
            show = item["data"]
            channel = self._find_channel_for_epg(show)
            if not channel:
                message_box(_("Could not match this programme to a playlist channel."),
                              _("Not Found"), wx.OK | wx.ICON_WARNING)
                return
        else:
            return

        def ready(url, is_catchup):
            IPTVClient._play_resolved_selection(self, channel, show if is_catchup else None,
                                                url, show_internal_player)
        IPTVClient._resolve_for_playback(self, channel, show, ready)

    def _play_resolved_selection(self, channel, show, url, show_internal_player):
        display_name = None
        if channel:
            display_name = (channel.get("name")
                            or channel.get("tvg-name")
                            or channel.get("tvg_name")
                            or channel.get("tvg-id")
                            or channel.get("tvg_id"))
        stream_kind = "catchup" if show else "live"
        if show:
            show_title = show.get("show_title") or show.get("title")
            if show_title:
                if display_name:
                    display_name = f"{show_title} - {display_name}"
                else:
                    display_name = show_title
        if not display_name:
            display_name = _("IPTV Stream")
        if show_internal_player is None:
            show_internal_player = self.show_player_on_enter

        self._launch_stream(
            url,
            display_name,
            stream_kind=stream_kind,
            channel=channel,
            show_internal_player=show_internal_player,
        )

    def _on_internal_player_closed(self, closed_frame=None) -> None:
        if closed_frame is not None and closed_frame is not getattr(self, "_internal_player_frame", None):
            return
        close_buffer = getattr(self, '_close_live_buffer_player', None)
        if callable(close_buffer):
            close_buffer()
        session = getattr(self, "_subtitle_session", None)
        if session and session.is_current(getattr(self, "_builtin_subtitle_token", None)):
            session.cancel_session()
        was_catchup = getattr(self, "_internal_player_stream_kind", "live") == "catchup"
        catchup_return = getattr(self, "_catchup_return", None)
        self._catchup_return = None
        # Nothing is playing any more, so no subtitle session is active.
        self._internal_player_frame = None
        self._internal_player_channel = None
        self._internal_player_audio_key = ""
        self._internal_player_stream_kind = "live"
        if was_catchup and catchup_return:
            # The programme was picked from a channel's catch-up list, so
            # closing the player goes back to that list, on that programme -
            # usually the next episode is what comes next - instead of
            # dropping the user at the top of the channel list.
            wx.CallAfter(self._return_to_catchup_list, catchup_return)

    def _return_to_catchup_list(self, catchup_return: Dict) -> None:
        """Reopen the catch-up list a closed catch-up playback started from."""
        try:
            if (not self or self.IsBeingDeleted() or not self.IsShown()
                    or getattr(self, "_suppress_recording_notifications", False)
                    or self._modal_box_is_open()
                    # A catch-up list for another channel, say: a second
                    # modal dialog on top of it would stack.
                    or _modal_dialog_is_open()
                    # Something is playing: do not pull the list over it.
                    or self._internal_player_has_media()):
                return
        except RuntimeError:
            return  # the frame is already gone: the app is quitting
        self._open_catchup_dialog(catchup_return.get("channel") or {},
                                  select_start=catchup_return.get("start", ""))

    def _return_to_catchup_after_download(self, channel, start: str) -> None:
        """After a box about a catch-up download: back to that channel's list.

        Download closes the catch-up list to start, so dismissing a box about
        that download used to leave the user at the channel list instead of on
        the programme they were trying to save.
        """
        if channel:
            wx.CallAfter(self._return_to_catchup_list,
                         {"channel": channel, "start": start or ""})

    def _ensure_internal_player(self) -> object:
        frame_class = _load_internal_player_frame_class()
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            try:
                if getattr(frame, "_destroyed", False):
                    frame = None
            except Exception:
                frame = None
        if frame:
            return frame
        settings = resolve_internal_player_settings(self.config)
        frame = frame_class(
            self,
            base_buffer_seconds=settings.base_buffer_seconds,
            max_buffer_seconds=settings.max_buffer_seconds,
            variant_max_mbps=settings.variant_max_mbps,
            on_cast=self._cast_from_internal_player,
            on_record=self._record_from_internal_player,
            on_close=lambda: self._on_internal_player_closed(frame),
            preferred_audio_tracks=list(self.config.get("preferred_audio_tracks") or []),
            prefer_audio_description=self._bool_pref(self.config.get("prefer_audio_description", False)),
            on_last_track_changed=self._on_player_last_audio_track_changed,
            last_audio_track=str(self.config.get("last_audio_track") or ""),
            channel_audio_track=self._remembered_channel_audio_track(
                getattr(self, "_internal_player_audio_key", "")),
            audio_output_device=str(self.config.get("audio_output_device") or ""),
            on_audio_device=self._on_player_audio_device,
            equalizer_settings=self.config.get("equalizer"),
            on_equalizer=self._on_player_equalizer,
            announcement_level=self.config.get("announcement_level", 2),
            announce_events=self.config.get("announce_events"),
            shortcut_config=self.config,
            speak_subtitles=self._bool_pref(self.config.get("speak_subtitles", False)),
            on_speak_subtitles=self._on_player_speak_subtitles,
            on_cue=self._on_player_subtitle_cue,
        )
        self._internal_player_frame = frame
        frame._cancel_requested_stream = lambda: IPTVClient._cancel_pending_portal_playback(self)
        configure_resume = getattr(frame, "configure_vod_resume", None)
        if callable(configure_resume):
            configure_resume(self.config, self._save_player_preferences)
        configure_sleep = getattr(frame, 'configure_sleep_preferences', None)
        if callable(configure_sleep):
            configure_sleep(self.config, self._save_player_preferences)
        return frame

    def _on_player_subtitle_cue(self, text: str, start_ms=None, end_ms=None,
                                source: str = "", track: str = "", generation: int = 0) -> None:
        """Route a cue from the built-in player into the shared speech manager.

        Without this the built-in player's cues never reached the manager, so
        the review commands ("Read current subtitle", "Review recent
        subtitles") always answered "No subtitle text available yet." - the
        app's own player could not use the feature the menu offers.
        """
        manager = getattr(self, "_subtitle_manager", None)
        if manager is None:
            return
        manager.on_cue(text=text, start_ms=start_ms, end_ms=end_ms,
                      source=source, track=track, generation=generation)

    @staticmethod
    def _channel_audio_key(channel: Optional[Dict[str, str]]) -> str:
        """Identity a channel keeps its remembered audio track under.

        Deliberately not :meth:`_channel_record_key`: that one includes the
        stream URL and the whole provider-data blob, which would bloat the
        config and lose the memory whenever a provider re-issues URLs. The
        display name is what stays the same for the user, and sharing it across
        playlists is a feature - the same channel from a second provider starts
        on the track already chosen for it.
        """
        if not isinstance(channel, dict):
            return ""
        name = (channel.get("name")
                or channel.get("tvg-name")
                or channel.get("tvg_name")
                or channel.get("tvg-id")
                or channel.get("tvg_id")
                or "")
        return str(name).strip().casefold()

    def _remembered_channel_audio_track(self, key: str) -> str:
        """The audio track this channel was last watched with, or ""."""
        if not key:
            return ""
        stored = self.config.get("channel_audio_tracks")
        if not isinstance(stored, dict):
            return ""
        return str(stored.get(key) or "").strip()

    def _remembered_channel_audio_track_index(self, key: str):
        """The track *slot* this channel was last watched with, or None.

        Kept beside the name memory because providers rename or renumber
        tracks between connections: when the remembered name no longer
        matches, the slot still points at the same audio. Optional[int] on
        purpose - None means "no memory", which is not the same as slot 0.
        """
        if not key:
            return None
        stored = self.config.get("channel_audio_track_indices")
        if not isinstance(stored, dict):
            return None
        index = stored.get(key)
        if isinstance(index, bool) or not isinstance(index, int):
            return None
        if index < 0 or index >= MAX_AUDIO_TRACKS:
            return None
        return index

    def _remember_channel_audio_track(self, key: str, name: str, index=None) -> bool:
        """Store this channel's track name (and slot). True when config changed.

        The slot rides along with every write so both memories stay in step:
        the name answers "which track did I pick", the slot survives the
        provider renaming it.
        """
        if not key or not name:
            return False
        stored = self.config.get("channel_audio_tracks")
        if not isinstance(stored, dict):
            stored = {}
        slots = self.config.get("channel_audio_track_indices")
        if not isinstance(slots, dict):
            slots = {}
        name_changed = stored.get(key) != name
        index_changed = slots.get(key) != index
        if not name_changed and not index_changed:
            return False
        # Re-insert at the end so the eviction in coerce_channel_audio_tracks
        # drops the channels nobody has watched in a long time first.
        stored.pop(key, None)
        stored[key] = name
        if index is None:
            slots.pop(key, None)
        else:
            slots.pop(key, None)
            slots[key] = index
        self.config["channel_audio_tracks"] = coerce_channel_audio_tracks(stored)
        self.config["channel_audio_track_indices"] = coerce_channel_audio_track_indices(slots)
        return True

    def _on_player_last_audio_track_changed(
            self, track_name: str, track_index=None) -> None:
        """Persist the track the user last chose by hand (survives restarts).

        Stored twice: against the channel that is playing, so it comes back the
        next time that channel is opened, and globally, so a channel with no
        memory of its own still starts on the track the user last chose.
        """
        name = (track_name or "").strip()
        if not name:
            return
        changed = self._remember_channel_audio_track(
            getattr(self, "_internal_player_audio_key", ""), name,
            track_index)
        if self.config.get("last_audio_track") != name:
            self.config["last_audio_track"] = name
            changed = True
        if not changed:
            return
        save_config(self.config)
        LOG.info("Last used audio track set to %s", name)

    def _on_player_speak_subtitles(self, enabled: bool) -> None:
        enabled = bool(enabled)
        if self.config.get("speak_subtitles") != enabled:
            self.config["speak_subtitles"] = enabled
            save_config(self.config)
        self._subtitle_manager.set_auto_speech(enabled)
        if not enabled:
            self._app_tts.stop()
        frame = getattr(self, "_internal_player_frame", None)
        if frame and not getattr(frame, "_destroyed", False):
            frame.set_speak_subtitles(enabled)
        if hasattr(self, "_subtitle_toggle_item"):
            self._subtitle_toggle_item.Check(enabled)

    # Player-independent subtitle commands (issue #45, item 1).
    # These work from the main window without the built-in player existing,
    # and resolve the currently active session via the session controller.

    def _on_toggle_subtitle_speech(self) -> None:
        """Toggle automatic subtitle speech (player-independent)."""
        enabled = not self._bool_pref(self.config.get("speak_subtitles", False))
        self._on_player_speak_subtitles(enabled)
        state = _("on") if enabled else _("off")
        self._speak_subtitles(_("Subtitle speech %s.") % state)
        if hasattr(self, "_subtitle_toggle_item"):
            self._subtitle_toggle_item.Check(enabled)

    def _on_read_current_subtitle(self) -> None:
        """Read the current subtitle cue (player-independent)."""
        frame = self._active_builtin_subtitle_player()
        if frame is not None:
            frame._read_current_subtitle()
            return
        if not self._subtitle_manager.read_current():
            # No cue yet: announce the state honestly.
            token = self._subtitle_session.session_token
            if token is None:
                self._speak_subtitles(_("No active subtitle session."))
            else:
                self._speak_subtitles(_("No subtitle text available yet."))

    def _on_read_previous_subtitle(self) -> None:
        """Read the previous subtitle cue (player-independent)."""
        frame = self._active_builtin_subtitle_player()
        if frame is not None:
            frame._review_subtitle(-1)
            return
        if not self._subtitle_manager.read_previous():
            self._speak_subtitles(_("No previous subtitle."))

    def _active_builtin_subtitle_player(self):
        if self._subtitle_session.is_current(self._builtin_subtitle_token):
            return getattr(self, "_internal_player_frame", None)
        return None

    def _on_review_recent_subtitles(self) -> None:
        """Show recent subtitle cues for review (player-independent)."""
        recent = self._subtitle_manager.get_recent(20)
        if not recent:
            self._speak_subtitles(_("No recent subtitles."))
            return
        # Build an accessible list dialog.
        lines = []
        for i, cue in enumerate(reversed(recent), 1):
            lines.append(f"{i}. {cue.text}")
        msg = "\n".join(lines)
        # Use a simple scrollable message dialog.
        dlg = wx.Dialog(self, title=_("Recent Subtitles"),
                        style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        sizer = wx.BoxSizer(wx.VERTICAL)
        text = wx.TextCtrl(dlg, value=msg,
                           style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_DONTWRAP)
        text.SetMinSize((500, 300))
        sizer.Add(text, 1, wx.EXPAND | wx.ALL, 10)
        btn_sizer = dlg.CreateButtonSizer(wx.OK)
        sizer.Add(btn_sizer, 0, wx.EXPAND | wx.ALL, 10)
        dlg.SetSizer(sizer)
        dlg.Fit()
        # Focus the text for screen-reader review.
        wx.CallAfter(text.SetFocus)
        dlg.ShowModal()
        dlg.Destroy()

    # ------------------------------------------------------- subtitle speech
    # Issue #37: player-independent subtitle speech. The screen reader
    # (JAWS/NVDA) keeps ownership of its voice, volume and audio endpoint;
    # the optional application-owned TTS backend owns its own volume and
    # output device instead. Neither ever affects the other.

    def _purge_app_voice(self) -> None:
        """Stop the application voice mid-sentence.

        The app voice speaks asynchronously, so a caption line kept talking
        after the user stopped playback, closed the player or switched
        channel - the previous channel's words were read out after the
        switch.
        """
        backend = getattr(self, "_app_tts", None)
        if backend is None:
            return
        try:
            backend.stop()
        except Exception:
            LOG.debug("IPTVClient._purge_app_voice: ignored exception", exc_info=True)

    def _speak_subtitle_cue(self, text: str) -> None:
        """Use only the selected backend; status messages contain no caption."""
        if getattr(self, "_subtitle_output_preview", False):
            return  # the audible device preview must not be interrupted by cues
        if self._subtitle_backend() != "app_tts":
            self._speak_subtitles(text)
            return
        policy = self.config.get("subtitle_app_device_policy", "pause")
        if self._app_tts.speak(text, device_policy=policy):
            self._app_tts_failure_announced = False
            return
        if not self._app_tts_failure_announced:
            self._app_tts_failure_announced = True
            if self._app_tts.last_result == SpeechResult.FAILED:
                self._speak_subtitles(_("Subtitle speech failed."))
            else:
                self._speak_subtitles(
                    _("Subtitle speech paused: the selected audio output "
                      "is unavailable."))

    def _on_subtitle_speak_error(self, text: str, _exc: Exception) -> None:
        """Accessible failure path (issue #37): a debug log alone is not
        enough; the user hears the failure as text through the live region."""
        self._speak_subtitles(_("Subtitle speech failed."))

    def _apply_app_tts_device_policy(self) -> None:
        """Keep the requested endpoint even while using an approved fallback."""
        policy = self.config.get("subtitle_app_device_policy", "pause")
        if self._app_tts.validate_output(policy):
            self._app_tts_failure_announced = False
            return
        if self._subtitle_backend() == "app_tts" and not self._app_tts_failure_announced:
            self._app_tts_failure_announced = True
            self._speak_subtitles(
                _("The selected audio output is unavailable. "
                  "Subtitle speech is paused."))

    def _check_subtitle_output(self, _event=None) -> None:
        # SAPI objects stay on their owning GUI/COM thread. Poll during active
        # sessions so a lost endpoint also purges an utterance already queued.
        if (not self._subtitle_output_preview
                and self._subtitle_backend() == "app_tts"
                and self._subtitle_session.session_token is not None):
            self._apply_app_tts_device_policy()

    def _subtitle_backend(self) -> str:
        backend = self.config.get("subtitle_speech_backend", "screen_reader")
        return backend if backend in ("screen_reader", "app_tts") else "screen_reader"

    def _set_subtitle_backend(self, backend: str) -> None:
        if backend == "app_tts" and not self._app_tts.available:
            message_box(
                _("The application voice is only available on Windows with SAPI."),
                _("Subtitle Speech"), wx.OK | wx.ICON_INFORMATION)
            return
        self.config["subtitle_speech_backend"] = backend
        self._app_tts.stop()
        save_config(self.config)
        self._sync_subtitle_speech_menu()
        if backend == "app_tts":
            self._speak_subtitles(_("Subtitle speech will use the application voice."))
        else:
            self._speak_subtitles(_("Subtitle speech will use your screen reader."))

    def _set_app_tts_volume(self) -> None:
        if not self._app_tts.available:
            return
        dlg = wx.Dialog(self, title=_("Application voice volume"))
        try:
            panel = wx.Panel(dlg)
            sizer = wx.BoxSizer(wx.VERTICAL)
            label = wx.StaticText(panel, label=_("Volume:"))
            slider = wx.Slider(panel, value=int(self._app_tts.volume),
                               minValue=0, maxValue=100,
                               style=wx.SL_HORIZONTAL | wx.SL_LABELS)
            sizer.Add(label, 0, wx.ALL, 8)
            sizer.Add(slider, 0, wx.EXPAND | wx.ALL, 8)
            buttons = wx.StdDialogButtonSizer()
            ok = wx.Button(panel, wx.ID_OK, _("OK"))
            cancel = wx.Button(panel, wx.ID_CANCEL, _("Cancel"))
            buttons.AddButton(ok)
            buttons.AddButton(cancel)
            buttons.Realize()
            sizer.Add(buttons, 0, wx.ALIGN_CENTER | wx.ALL, 8)
            panel.SetSizer(sizer)
            sizer.Fit(dlg)
            slider.SetFocus()
            if dlg.ShowModal() == wx.ID_OK:
                level = int(slider.GetValue())
                if self._app_tts.set_volume(level):
                    self.config["subtitle_app_volume"] = level
                    save_config(self.config)
        finally:
            dlg.Destroy()

    def _set_app_tts_rate(self) -> None:
        if not self._app_tts.available:
            return
        dlg = wx.Dialog(self, title=_("Application voice speed"))
        user_guide.set_help_topic(dlg, "subtitle-speech")
        try:
            panel = wx.Panel(dlg)
            sizer = wx.BoxSizer(wx.VERTICAL)
            caption = _("Speech speed (-10 to 10; 0 is normal):")
            label = wx.StaticText(panel, label=caption)
            slider = wx.Slider(panel, value=self._app_tts.rate, minValue=-10, maxValue=10,
                               style=wx.SL_HORIZONTAL | wx.SL_LABELS)
            slider.SetName(caption)
            sizer.Add(label, 0, wx.ALL, 8)
            sizer.Add(slider, 0, wx.EXPAND | wx.ALL, 8)
            buttons = wx.StdDialogButtonSizer()
            buttons.AddButton(wx.Button(panel, wx.ID_OK, _("OK")))
            buttons.AddButton(wx.Button(panel, wx.ID_CANCEL, _("Cancel")))
            buttons.Realize()
            sizer.Add(buttons, 0, wx.ALIGN_CENTER | wx.ALL, 8)
            panel.SetSizer(sizer)
            sizer.Fit(dlg)
            slider.SetFocus()
            if dlg.ShowModal() == wx.ID_OK:
                if self._app_tts.set_rate(slider.GetValue()):
                    self.config["subtitle_app_rate"] = self._app_tts.rate
                    save_config(self.config)
                else:
                    message_box(_("Could not change the application voice speed."),
                                _("Subtitle Speech"), wx.OK | wx.ICON_ERROR)
        finally:
            dlg.Destroy()

    def _choose_app_tts_output(self) -> None:
        """Preview a stable output ID, restoring the exact prior choice on No."""
        if not self._app_tts.available:
            return
        outputs = self._app_tts.list_output_devices()
        previous = self._app_tts.selected_output
        labels = [_("System default")] + [output.name for output in outputs]
        # Duplicate friendly names remain separate choices, with distinct IDs.
        for i in range(1, len(labels)):
            if sum(output.name == outputs[i - 1].name for output in outputs) > 1:
                labels[i] += f" ({i})"
        identities = [""] + [output.id for output in outputs]
        dlg = wx.SingleChoiceDialog(
            self, _("Output device for the application voice:"),
            _("Application voice output"), labels)
        try:
            if previous in identities:
                dlg.SetSelection(identities.index(previous))
            if dlg.ShowModal() != wx.ID_OK:
                return
            index = dlg.GetSelection()
            if not 0 <= index < len(identities):
                return
            choice, name = identities[index], labels[index]
        finally:
            dlg.Destroy()
        self._subtitle_output_preview = True
        keep = False
        try:
            selected = self._app_tts.set_output(choice) if choice else self._app_tts.reset_output()
            if not selected:
                message_box(_("Could not select that output device."),
                            _("Subtitle Speech"), wx.OK | wx.ICON_WARNING)
                return
            if not self._app_tts.speak(_("This is the application voice.")):
                message_box(_("Subtitle speech failed."),
                            _("Subtitle Speech"), wx.OK | wx.ICON_WARNING)
                return
            keep = message_box(
                _("Keep this output device?\n{name}").format(name=name),
                _("Subtitle Speech"), wx.YES_NO | wx.ICON_QUESTION) == wx.YES
            if keep:
                self.config["subtitle_app_output"] = self._app_tts.selected_output
                save_config(self.config)
                self._app_tts_failure_announced = False
                self._speak_subtitles(
                    _("Application voice output: {name}").format(name=name))
        finally:
            self._app_tts.stop()
            if not keep:
                if previous:
                    self._app_tts.set_output(previous)
                else:
                    self._app_tts.reset_output()
            self._subtitle_output_preview = False

    def _set_app_tts_device_policy(self, policy: str) -> None:
        if policy not in ("pause", "default"):
            return
        self.config["subtitle_app_device_policy"] = policy
        self._app_tts.stop()
        self._apply_app_tts_device_policy()
        save_config(self.config)
        self._sync_subtitle_speech_menu()
        if policy == "pause":
            self._speak_subtitles(
                _("If the output device disappears, subtitle speech pauses "
                  "until it returns."))
        else:
            self._speak_subtitles(
                _("If the output device disappears, the application voice "
                  "falls back to the system default."))

    def _show_subtitle_capabilities(self) -> None:
        """Honest per-player report of subtitle-text capabilities (issue #37)."""
        players = ["built-in", "MPV", "VLC", "MPC", "MPC-BE", "PotPlayer", "Kodi"]
        lines = []
        for player in players:
            desc = self._subtitle_manager.describe_capability(
                player, "timed_cues", _)
            label = _("Built-in Player") if player == "built-in" else player
            lines.append(f"{label}: {desc}")
        lines.append("")
        lines.append(_("Only players with a documented timed-text API can provide "
                        "subtitle words. The built-in player reads SRT, ASS, SSA and WebVTT "
                        "files; MPV works through the application's own session."))
        message_box("\n".join(lines), _("Subtitle Capabilities"),
                    wx.OK | wx.ICON_INFORMATION)

    def _sync_subtitle_speech_menu(self) -> None:
        backend = self._subtitle_backend()
        for item, value in getattr(self, "_subtitle_backend_items", []):
            item.Check(value == backend)
        policy = self.config.get("subtitle_app_device_policy", "pause")
        for item, value in getattr(self, "_subtitle_device_policy_items", []):
            item.Check(value == policy)
        for item in getattr(self, "_subtitle_app_tts_items", []):
            item.Enable(self._app_tts.available)

    def _on_mpv_subtitle_state(self, state: str) -> None:
        """Called only through the active session's validated UI dispatcher."""
        if state == "available":
            return
        if state == "first_cue":
            if self._subtitle_manager.auto_speech:
                self._speak_subtitles(_("MPV subtitle speech on."))
            return
        if state in ("unavailable", "bitmap"):
            self._speak_subtitles(_("MPV subtitle speech unavailable."))

    def _on_player_audio_device(self, device_id: str) -> None:
        """Persist the audio output device chosen in the built-in player."""
        device_id = (device_id or "").strip()
        if self.config.get("audio_output_device", "") == device_id:
            return
        self.config["audio_output_device"] = device_id
        save_config(self.config)
        LOG.info("Audio output device set to %s", device_id or "system default")

    def _on_player_equalizer(self, settings) -> None:
        """Persist the equalizer chosen in the built-in player."""
        import equalizer as _equalizer
        settings = _equalizer.normalize(settings)
        if self.config.get("equalizer") == settings:
            return
        self.config["equalizer"] = settings
        save_config(self.config)
        LOG.info("Equalizer set to %s (enabled=%s)",
                 settings["preset"], settings["enabled"])

    def _show_audio_preference_dialog(self, _event=None):
        dlg = AudioTrackPreferenceDialog(
            self,
            keywords=list(self.config.get("preferred_audio_tracks") or []),
            prefer_audio_description=self._bool_pref(self.config.get("prefer_audio_description", False)),
        )
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            keywords = dlg.get_keywords()
            prefer_audio_description = dlg.get_prefer_audio_description()
        finally:
            dlg.Destroy()
        self.config["preferred_audio_tracks"] = keywords
        self.config["prefer_audio_description"] = prefer_audio_description
        save_config(self.config)
        # An open player picks the change up for the next channel it is given.
        frame = getattr(self, "_internal_player_frame", None)
        setter = getattr(frame, "set_preferred_audio_tracks", None) if frame is not None else None
        if callable(setter):
            try:
                setter(keywords, prefer_audio_description=prefer_audio_description)
            except Exception:
                LOG.debug("IPTVClient._show_audio_preference_dialog: ignored exception", exc_info=True)

    def _launch_stream(
        self,
        url: str,
        title: Optional[str] = None,
        *,
        stream_kind: str = "live",
        channel: Optional[Dict[str, str]] = None,
        show_internal_player: Optional[bool] = None,
        focus_player: bool = True,
        _buffer_bypass: bool = False,
        force_internal: bool = False,
        initial_position_ms: Optional[int] = None,
        _queue_ticket=None,
    ):
        queue = getattr(self, "_recording_queue", None)
        if _queue_ticket is not None:
            if queue is None or queue.ticket is not _queue_ticket:
                return
        elif queue is not None and queue.playing:
            queue.stop()
        self._playback_request = None
        worker = getattr(self, "_portal_playback_worker", None)
        if worker is not None:
            worker.cancel()
        self._continuation_request = getattr(self, "_continuation_request", 0) + 1
        LOG.info("_launch_stream called: url=%s, title=%s, player=%s", url, title, self.default_player)
        if not url:
            LOG.warning("_launch_stream: No URL provided")
            message_box(_("Could not find stream URL for this selection."), _("Not Found"),
                          wx.OK | wx.ICON_WARNING)
            return
        intercept = getattr(self, '_intercept_live_buffer', None)
        if not _buffer_bypass and callable(intercept) and intercept(
                url, title, stream_kind, channel, show_internal_player, focus_player):
            return
        if IPTVClient._single_stream_provider_has_recording(self, url):
            message_box(IPTVClient._single_stream_provider_refusal(self),
                        _("Launch Error"), wx.OK | wx.ICON_WARNING)
            return
        if show_internal_player is None:
            show_internal_player = self.show_player_on_enter

        # Check if casting
        caster = getattr(self, "caster", None)
        if not force_internal and caster and caster.is_connected():
            try:
                device = caster.active_device
                device_name = device.display_name
                self._subtitle_session.cancel_session(stop_playback=True)

                def failed(error):
                    message_box(_("Casting failed: {error}").format(error=error) + "\n\n"
                                + _("Disconnected from the cast device. "
                                    "Open the cast menu to pick another device."),
                                _("Casting Error"), wx.OK | wx.ICON_ERROR)

                IPTVClient._start_cast_request(self, caster, url, title or _("IPTV Stream"),
                                               failed=failed, channel=channel, device=device)

                message_box(_("Casting to {device}...").format(device=device_name), _("Casting"), wx.OK | wx.ICON_INFORMATION)
                return
            except Exception as e:
                message_box(_("Failed to cast: {error}").format(error=e), _("Casting Error"), wx.OK | wx.ICON_ERROR)
                # Fallback to local player? No, user expects cast.
                return

        player = "Built-in Player" if force_internal else self.default_player
        stream_headers = channel_http_headers(channel)
        custom_path = self.config.get("custom_player_path", "")

        if player in {"Built-in Player", "player_Internal", "internal", "Internal"}:
            player = "Built-in Player"
            try:
                frame = self._ensure_internal_player()
            except InternalPlayerUnavailableError as err:
                detail = str(err)
                message_box(_("Built-in player unavailable:\n{detail}").format(detail=detail), _("Launch Error"), wx.OK | wx.ICON_ERROR)
                return
            display_title = title or _("IPTV Stream")
            try:
                prepare_resume = getattr(frame, "prepare_vod_resume", None)
                source_generation = getattr(self, "_playlist_load_token", None)
                frame._resume_validate = lambda: source_generation == getattr(self, "_playlist_load_token", None)
                try:
                    if callable(prepare_resume):
                        item = channel if stream_kind in {"live", "vod"} else None
                        if initial_position_ms is not None:
                            if not item or not item.get("local-recording"):
                                raise ValueError(_("The recording file is no longer available."))
                            if prepare_resume(item, position_ms=initial_position_ms) is False:
                                return
                        elif prepare_resume(item) is False:
                            return
                finally:
                    frame._resume_validate = None
            except Exception as err:
                frame._resume_prepared = None
                message_box(_("Could not prepare saved playback:\n{error}").format(error=err),
                            _("Continue Watching"), wx.OK | wx.ICON_ERROR)
                return
            try:
                token = self._subtitle_session.activate_session("builtin-file")
                self._builtin_subtitle_token = token
                frame.set_subtitle_sink(self._subtitle_session.bind(token))
                if show_internal_player:
                    frame.Enable(True)
                    frame.Show()
                    if focus_player:
                        frame.Raise()
                        frame.SetFocus()
                else:
                    # Keep frame disabled and hidden to avoid accessibility focus.
                    frame.Enable(False)
                    frame.Hide()
                # The Record button in the player acts on this channel, so the
                # player has to know which one it is now showing.
                self._internal_player_channel = channel
                self._internal_player_stream_kind = stream_kind
                # The remembered track is per channel, so it has to be handed
                # over before play() arms the preference - and handed over even
                # when it is empty, or the previous channel's track would leak
                # into this one.
                self._internal_player_audio_key = self._channel_audio_key(channel)
                prepare_volume = getattr(self, "_prepare_channel_volume", None)
                if callable(prepare_volume):
                    prepare_volume(frame, channel if stream_kind == "live" else None)
                setter = getattr(frame, "set_channel_audio_track", None)
                if callable(setter):
                    setter(self._remembered_channel_audio_track(
                        self._internal_player_audio_key))
                index_setter = getattr(frame, "set_channel_audio_track_index", None)
                if callable(index_setter):
                    index_setter(self._remembered_channel_audio_track_index(
                        self._internal_player_audio_key))
                # A new stream is a new subtitle session: the shared manager
                # drops the previous channel's cues, so "Read current
                # subtitle" cannot answer with the last line of the channel
                # the user just left.
                if stream_kind == "live" and (channel or {}).get("kind") == "movie":
                    stream_kind = "vod"
                    self._internal_player_stream_kind = stream_kind
                buffered = getattr(self, '_live_buffer_current', None)
                frame._buffer_owned_url = url if buffered and buffered['url'] == url else None
                import episode_continuation_ui
                episode_continuation_ui.prepare(self, frame, channel)
                frame._recording_queue = queue
                frame._recording_queue_ticket = _queue_ticket
                frame.play(
                    url,
                    display_title,
                    stream_kind=stream_kind,
                    headers=stream_headers,
                    video_visible=show_internal_player,
                    focus_controls=focus_player,
                    dispatcharr=bool((channel or {}).get("dispatcharr")),
                    # A radio station may carry cover art. The player has to
                    # know the media is audio-only, or its still video track
                    # arms the video watchdog and restarts the stream every
                    # ten seconds while the audio plays perfectly well.
                    audio_only=(media_type.channel_media_from_metadata(channel or {})
                                == media_type.MEDIA_AUDIO),
                )
                announce = getattr(frame, "_update_status_label", None)
                if callable(announce):
                    announce(display_title, priority=2)
                if stream_kind == "live":
                    self._remember_played_channel(channel)
                self._sync_internal_player_record_state()
                if not show_internal_player and (focus_player or _queue_ticket is None):
                    wx.CallAfter(self._restore_main_focus)
                if _queue_ticket is not None:
                    return True
            except Exception as err:
                frame._resume_prepared = None
                self._subtitle_session.cancel_session()
                message_box(_("Failed to start built-in player:\n{error}").format(error=err), _("Launch Error"), wx.OK | wx.ICON_ERROR)
            return

        def playback_result(ok, error):
            # For asynchronous MPV this runs only after the process is owned,
            # on the UI dispatcher and after validating the playback token.
            if not ok:
                self._subtitle_session.cancel_session()
                message_box(_("Failed to launch {player}:\n{error}").format(
                    player=player, error=error), _("Launch Error"), wx.OK | wx.ICON_ERROR)
            elif stream_kind == "live":
                self._remember_played_channel(channel)

        # Accepting a background request is not proof that a player started.
        # Collect captions even with automatic speech off; commit history only
        # from the launch result, including the owned playback-only fallback.
        ok, err = self.player_launcher.launch(
            player, url, custom_path,
            subtitle_session=self._subtitle_session,
            subtitle_state_cb=self._on_mpv_subtitle_state,
            playback_result_cb=playback_result,
        )
        if not ok:
            playback_result(False, err)

    def _restore_main_focus(self) -> None:
        """Restore focus to channel list only if this window is active."""
        try:
            if self.IsShown() and self.IsActive():
                self.channel_list.SetFocus()
        except Exception:
            LOG.debug("IPTVClient._restore_main_focus: ignored exception", exc_info=True)

    def _record_from_internal_player(self) -> None:
        """Record (or stop recording) whatever the built-in player is showing."""
        channel = getattr(self, "_internal_player_channel", None)
        if not channel:
            message_box(_("Nothing is playing in the built-in player."),
                        _("Record"), wx.OK | wx.ICON_INFORMATION)
            return
        if getattr(self, "_internal_player_stream_kind", "live") != "live":
            # Catch-up already has its own finite-window download, which knows
            # when to stop; an open-ended live recording of it would not.
            message_box(
                _("This is a catch-up stream. Use Download in the catch-up "
                  "list to save it."),
                _("Record"), wx.OK | wx.ICON_INFORMATION)
            return
        self._record_channel(channel)
        self._sync_internal_player_record_state()

    def _sync_internal_player_record_state(self) -> None:
        """Keep the player's Record button in step with the recorder."""
        frame = getattr(self, "_internal_player_frame", None)
        if frame is None or not hasattr(frame, "set_recording_state"):
            return
        channel = getattr(self, "_internal_player_channel", None)
        try:
            key = self._channel_record_key(channel) if channel else None
            active = bool(key and (key in getattr(self, "_pending_recording_starts", {})
                                   or self.recorder.is_recording(key)))
            frame.set_recording_state(active)
        except Exception:
            LOG.debug("IPTVClient._sync_internal_player_record_state: ignored exception",
                      exc_info=True)

    def _cast_from_internal_player(self, url: str, title: str, headers: Dict[str, object]) -> None:
        if not url:
            message_box(_("No active stream to cast."), _("Casting"), wx.OK | wx.ICON_WARNING)
            return

        caster = self._ensure_caster()
        # The device list and the failure box belong to the player. Owned by
        # the main window, closing them handed focus to that (usually hidden)
        # window, and the player was left with no focus: Tab did nothing and
        # NVDA could not reach a single control.
        player = getattr(self, "_internal_player_frame", None)
        owner = player if player and player.IsShown() else self

        def cast_failed(err):
            message_box(_("Failed to cast: {error}").format(error=err), _("Casting Error"),
                        wx.OK | wx.ICON_ERROR, owner)
            # The player can be closed while this box waits; a destroyed
            # wx object raises on every call.
            if owner is player and _window_alive(player) and player.IsShown():
                player.Raise()
                player.cast_btn.SetFocus()

        def start_cast(device):
            def finished():
                self._handoff_internal_player_after_cast(url, title)
                message_box(_("Casting to {device}...").format(device=device.display_name),
                            _("Casting"), wx.OK | wx.ICON_INFORMATION)

            try:
                IPTVClient._start_cast_request(self, caster, url, title, failed=cast_failed,
                                               finished=finished, device=device, headers=headers)
            except RuntimeError as error:
                cast_failed(error)

        if caster.is_connected() and caster.active_device:
            start_cast(caster.active_device)
            return

        dlg = CastDiscoveryDialog(owner, caster)
        try:
            if dlg.ShowModal() == wx.ID_OK:
                device = dlg.get_selected_device()
                if device:
                    start_cast(device)
        finally:
            dlg.Destroy()

    def _start_cast_request(self, caster, url, title, *, failed, finished=None, **options):
        request = caster.begin_playback_request()
        playback = getattr(self, "_continuation_request", None)

        def deliver(error):
            if (not caster.is_current_request(request)
                    or getattr(self, "_closing_application", False)):
                return
            self._active_cast_source_url = url if error is None else ""
            if error is not None:
                failed(error)
            elif finished is not None and playback == getattr(self, "_continuation_request", None):
                finished()

        def work():
            try:
                caster.play(url, title, request=request,
                            exclusive=bool(single_stream_provider_key(url)), **options)
            except Exception as error:
                try:
                    if not caster.disconnect(request=request):
                        return
                except Exception:
                    LOG.debug("Could not clean up failed cast", exc_info=True)
                wx.CallAfter(deliver, error)
            else:
                wx.CallAfter(deliver, None)

        threading.Thread(target=work, daemon=True).start()

    def _handoff_internal_player_after_cast(self, url=None, title=None, stream_kind=None, channel=None):
        self._subtitle_session.cancel_session(stop_playback=True)
        # Stop and hide the built-in player, then (optionally) relaunch the stream
        # in the user's preferred external player. Guard all variables to avoid
        # NameErrors when called without arguments.
        frame = getattr(self, "_internal_player_frame", None)
        if frame:
            try:
                if url is None:
                    url = getattr(frame, "_current_url", None) or getattr(frame, "_last_resolved_url", None)
                if title is None:
                    title = getattr(frame, "_current_title", None)
                if stream_kind is None:
                    stream_kind = getattr(frame, "_current_stream_kind", None)
            except Exception:
                LOG.debug("IPTVClient._handoff_internal_player_after_cast: ignored exception", exc_info=True)
            try:
                frame.stop(manual=True)
            except Exception:
                LOG.debug("IPTVClient._handoff_internal_player_after_cast: ignored exception", exc_info=True)
            try:
                frame.Hide()
            except Exception:
                LOG.debug("IPTVClient._handoff_internal_player_after_cast: ignored exception", exc_info=True)

        player = self.default_player
        
        # If the user prefers the built-in player, just stop/hide and return.
        if player in {"Built-in Player", "player_Internal", "internal", "Internal"}:
            return

        # Ensure we have sane defaults.
        if not title:
            title = "IPTV Stream"
        if not stream_kind:
            stream_kind = "live"
        # If we don't have a URL, there's nothing to hand off.
        if not url:
            return

        # Use generic launch method for external player
        self._launch_stream(url, title, stream_kind=stream_kind, channel=channel, show_internal_player=False)

    def _open_catchup_dialog(self, channel: Dict[str, str], select_start: str = ""):
        # The fuzzy channel match and recent-programmes query run over a
        # multi-million-row guide (candidate LIKE scans plus per-candidate
        # availability probes), and seconds more while an EPG import saturates
        # the disk. That on the GUI thread freezes the whole app - the exact
        # failure the search path documents - so the lookup runs on the EPG
        # executor and the dialog opens through CallAfter, like View EPG and
        # What's On Now already do. The flag keeps a second press during the
        # lookup from queueing a second dialog.
        if getattr(self, "_catchup_dialog_open", False):
            return
        self._catchup_dialog_open = True

        def failed():
            self._catchup_dialog_open = False
            self._show_or_queue_message_box(
                _("EPG Not Available"), _("Catch-up"), wx.OK | wx.ICON_ERROR)

        def fetch():
            try:
                programmes = self._get_catchup_programmes(channel)
            except Exception:
                LOG.exception("Catch-up programme lookup failed")
                wx.CallAfter(failed)
            else:
                wx.CallAfter(self._show_catchup_dialog, channel, programmes, select_start)

        try:
            self._epg_executor.submit(fetch)
        except Exception:
            LOG.exception("Could not submit catch-up programme lookup")
            failed()

    def _show_catchup_dialog(self, channel: Dict[str, str],
                             programmes: List[Dict[str, str]],
                             select_start: str = ""):
        try:
            if not programmes:
                message_box(_("No catch-up programmes are available for this channel."),
                              _("Catch-up"), wx.OK | wx.ICON_INFORMATION)
                return
            dlg = CatchupDialog(self, channel.get("name", ""), programmes,
                                initial_start=select_start)
            try:
                action = dlg.ShowModal()
                if action not in (wx.ID_OK, wx.ID_SAVE):
                    return
                selected = dlg.get_selection()
                if not selected:
                    return
                show = {
                    "channel_id": selected.get("channel_id", ""),
                    "channel_name": channel.get("name", selected.get("channel_name", "")),
                    "show_title": selected.get("title", ""),
                    "start": selected.get("start", ""),
                    "end": selected.get("end", "")
                }
                if action == wx.ID_SAVE:
                    self._download_catchup_programme(channel, show)
                    return
                display = selected.get("title") or self._channel_display_name(channel)

                def ready(url, _is_catchup):
                    self._launch_stream(url, display, stream_kind="catchup", channel=channel)
                    self._catchup_return = {"channel": channel, "start": show["start"]}

                def failed(error):
                    template = (_("Provider error: {error}") if isinstance(error, ProviderError)
                                else _("Unable to prepare catch-up stream:\n{error}"))
                    message_box(template.format(error=error), _("Catch-up"), wx.OK | wx.ICON_ERROR)

                IPTVClient._resolve_for_playback(self, channel, show, ready, archive=True, on_error=failed)
            finally:
                dlg.Destroy()
        finally:
            self._catchup_dialog_open = False

    def _padded_catchup_window(self, show):
        """Programme window widened by the Schedule Padding minutes.

        Scheduled recordings start ``pre`` minutes early and run ``post``
        minutes past the end; a catch-up download asks the provider for the
        same window. Returns ``(start_dt, end_dt)`` or None when the show's
        times cannot be parsed.
        """
        try:
            start_dt = self._parse_epg_time(show.get("start", ""))
            end_dt = self._parse_epg_time(show.get("end", ""))
        except (TypeError, ValueError):
            return None
        pre_minutes, post_minutes = _archive_padding(self.config or {}, show)
        return (start_dt - datetime.timedelta(minutes=pre_minutes),
                end_dt + datetime.timedelta(minutes=post_minutes))

    def _prepare_archive_download(self, channel, show):
        padded = self._padded_catchup_window(show)
        if padded is None:
            raise ValueError(_("Invalid programme times."))
        padded_start, padded_end = padded
        pre_minutes, post_minutes = _archive_padding(self.config, show)
        if pre_minutes or post_minutes:
            LOG.info("Catch-up download window padded by %d+%d minutes for %s",
                     pre_minutes, post_minutes, show.get("start", ""))
        duration = max(1.0, (padded_end - padded_start).total_seconds())
        # Availability and the catch-up window are checked against the
        # programme itself: a padded end can still lie in the future for a
        # show that just finished, and pre-padding must not make a show
        # look older than the archive window allows.
        url, is_catchup = self._resolve_show_url(channel, show)
        if not is_catchup:
            raise ProviderError(_("This programme is not available as catch-up content yet."))
        # Then ask the provider for the padded window, falling back to the
        # programme-exact URL when the padded one cannot be built.
        url = self._resolve_catchup_url(channel, padded_start, padded_end) or url
        return url, duration

    def _download_catchup_programme(self, channel: Dict[str, str], show: Dict[str, str], *, prepared=None):
        """Save a completed catch-up programme using its finite EPG time window."""
        if getattr(self, "_closing_application", False):
            return
        if prepared is None and channel.get("provider-type") == "stalker":
            from background_tasks import start_operation
            programme = dict(show)
            channel = dict(channel)
            identity = self._channel_record_key(channel), programme.get("start"), programme.get("end")
            operation = "catchup-address:" + hashlib.sha256(repr(identity).encode("utf-8", "replace")).hexdigest()

            def resolved(result, error):
                if getattr(self, "_closing_application", False):
                    return
                try:
                    if error is not None:
                        IPTVClient._report_catchup_preparation_error(self, channel, programme, error)
                    else:
                        self._download_catchup_programme(channel, programme, prepared=result)
                finally:
                    IPTVClient._recording_work_released(self)

            start_operation(self, operation,
                            lambda: IPTVClient._prepare_archive_download(self, channel, programme),
                            resolved, wx.CallAfter)
            return
        try:
            url, duration = prepared or IPTVClient._prepare_archive_download(self, channel, show)
        except (ProviderError, TypeError, ValueError) as err:
            IPTVClient._report_catchup_preparation_error(self, channel, show, err)
            return

        title = show.get("show_title") or show.get("title") or self._channel_display_name(channel)
        display_name = _("{title} - {channel}").format(
            title=title, channel=self._channel_display_name(channel))
        identity = "{channel}|{start}|{end}".format(
            channel=self._channel_record_key(channel), start=show.get("start", ""), end=show.get("end", ""))
        key = "catchup:" + hashlib.sha256(identity.encode("utf-8", errors="replace")).hexdigest()
        if self.recorder.is_recording(key):
            message_box(_("This catch-up programme is already downloading."),
                          _("Catch-up Download"), wx.OK | wx.ICON_INFORMATION)
            self._return_to_catchup_after_download(None if show.get("from_schedule") else channel, show.get("start", ""))
            return
        # Issue #33: catch-up/archive downloads classify the channel the same
        # way live recordings do, so a radio archive records audio-only.
        fmt, _media, _source = self._recording_format_for_channel(channel)
        # Do this before the redirect/direct-file and audio probes.  Those are
        # media requests too, and would otherwise consume Teleelevidenie's
        # sole connection before ffmpeg gets a chance to start. A background
        # classification probe is preempted for the same reason.
        if IPTVClient._single_stream_provider_busy(self, url):
            message_box(IPTVClient._single_stream_provider_refusal(self),
                        _("Catch-up Download"), wx.OK | wx.ICON_WARNING)
            return
        probes = getattr(self, "_pending_catchup_probes", None)
        if probes is None:
            probes = self._pending_catchup_probes = set()
        if key in probes or key in getattr(self, "_pending_catchup_starts", ()):
            return
        audio_intent = self._recording_audio_intent(channel)
        probes.add(key)

        def release_probe():
            probes.discard(key)
            IPTVClient._recording_work_released(self)

        def begin():
            try:
                if retiring is not None:
                    retiring.result()
                if not getattr(self, "_closing_application", False):
                    self._begin_catchup_download(channel, url, display_name, key, show,
                                                 duration, fmt, None, audio_intent)
            except Exception as error:
                wx.CallAfter(IPTVClient._report_catchup_preparation_error, self, channel, show, error)
            finally:
                # The starter was posted first. Keep one pending operation
                # visible until wx has handed it over to recording admission.
                wx.CallAfter(release_probe)

        try:
            retiring = IPTVClient._retire_media_probes(self, channel)
            threading.Thread(target=begin, daemon=True).start()
        except RuntimeError as error:
            release_probe()
            IPTVClient._report_catchup_preparation_error(self, channel, show, error)

    def _report_catchup_preparation_error(self, channel, show, error):
        if getattr(self, "_closing_application", False):
            return
        if isinstance(error, ProviderError):
            message = _("Provider error: {error}").format(error=error)
        else:
            message = _("Unable to prepare catch-up download:\n{error}").format(error=error)
        message_box(message, _("Catch-up Download"), wx.OK | wx.ICON_ERROR)
        self._return_to_catchup_after_download(None if show.get("from_schedule") else channel, show.get("start", ""))

    def _begin_catchup_download(self, channel, hls_url, display_name, key, show,
                                duration, fmt, retry_of: Optional[int] = None,
                                audio_intent=None):
        """Worker thread: probe for the fast direct file, then start on the UI thread.

        ``retry_of`` is the recorder id of a failed attempt this run replaces;
        the retry budget travels with it so attempts cannot multiply.
        """
        # A catch-up URL built from a ``catchup="append"`` template carries the
        # channel's M3U ``|User-Agent=...`` tail. Players understand that pipe;
        # a HEAD probe and ffmpeg do not - it goes out as part of the query
        # string, so every direct-file probe fails and the download quietly
        # falls back to the HLS playlist, which paces itself in real time.
        # Strip the tail and keep the headers it was carrying.
        fetch_url, url_headers = split_stream_modifiers(hls_url)
        headers = merge_headers(channel_http_headers(channel), url_headers)
        url = fetch_url
        # Probe the padded window first (some backends slice the archive on
        # demand), then the programme-exact one (teleelevidenie stores only
        # per-programme files). Whichever answers is the fast download; a
        # programme-exact file simply means the padding minutes are not
        # available on the fast path.
        try:
            prog_start = self._parse_epg_time(show.get("start", ""))
            prog_end = self._parse_epg_time(show.get("end", ""))
            windows = [(int(prog_start.timestamp()),
                        int((prog_end - prog_start).total_seconds()))]
            padded = self._padded_catchup_window(show)
            if padded is not None:
                padded_start, padded_end = padded
                if (int(padded_start.timestamp()), int((padded_end - padded_start).total_seconds())) \
                        != windows[0]:
                    windows.insert(0, (int(padded_start.timestamp()),
                                       int((padded_end - padded_start).total_seconds())))
            # All windows in one call: probing them one call at a time let the
            # padded window's walk open teleelevidenie's archive stream, and
            # the exact file was then refused with 403.
            direct = catchup_direct.direct_download_url(fetch_url, windows, headers)
            if direct:
                LOG.info("Catch-up: using fast direct download URL")
                url = direct
                # The direct file can live on another host - the provider
                # redirected there. The channel's credentials must not
                # follow it: ffmpeg would send the provider's cookie to a
                # stranger, and so would the audio probe below.
                headers = catchup_direct.headers_for_host(headers, fetch_url, direct)
        except (TypeError, ValueError):
            LOG.debug("Catch-up direct URL probe skipped: programme window is not valid",
                      exc_info=True)
        audio_choice = None
        if audio_intent:
            audio_choice = self._recording_audio_choice(url, headers, audio_intent)
            # Reading the tracks opened the stream. A one-stream provider holds
            # that session for a moment after it closes, and ffmpeg asking again
            # inside it is refused with 403 - on every retry, too.
            catchup_direct.settle_media_session()
        wx.CallAfter(self._start_catchup_recording, url, display_name, key, show,
                     duration, fmt, headers, channel, hls_url, retry_of,
                     audio_intent, audio_choice)

    def _start_catchup_recording(self, url, display_name, key, show, duration,
                                 fmt, headers, channel=None, hls_url=None,
                                 retry_of: Optional[int] = None,
                                 audio_intent=None, audio_choice=None):
        """Admit one download and open its progress window when it starts."""
        if getattr(self, "_closing_application", False):
            return
        if retry_of is not None and retry_of not in getattr(self, "_catchup_retry_state", {}):
            # Cancel can arrive while the retry delay or media probe is pending.
            self._close_catchup_dialog(retry_of)
            return
        pending = getattr(self, "_pending_catchup_starts", None)
        if pending is None:
            pending = self._pending_catchup_starts = set()
        if key in pending:
            if retry_of is not None:
                IPTVClient._end_catchup_retry(self, retry_of)
            return
        if self.recorder.is_recording(key):  # re-checked: the probe ran async
            if retry_of is not None:
                IPTVClient._end_catchup_retry(self, retry_of)
            message_box(_("This catch-up programme is already downloading."),
                          _("Catch-up Download"), wx.OK | wx.ICON_INFORMATION)
            self._return_to_catchup_after_download(None if show.get("from_schedule") else channel, show.get("start", ""))
            return
        provider_url = hls_url or url
        if IPTVClient._single_stream_provider_busy(self, provider_url):
            if retry_of is not None:
                IPTVClient._end_catchup_retry(self, retry_of)
            message_box(IPTVClient._single_stream_provider_refusal(self),
                        _("Catch-up Download"), wx.OK | wx.ICON_WARNING)
            self._return_to_catchup_after_download(None if show.get("from_schedule") else channel, show.get("start", ""))
            return
        try:
            # The file is named for when the programme aired, as the EPG lists
            # it, not for whenever it happened to be downloaded.
            aired = utc_to_local(datetime.datetime.strptime(
                show.get("start", ""), "%Y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc))
        except (TypeError, ValueError):
            aired = None
        # The programme length the completion check compares against: the
        # padded window minus the padding minutes that stretched it.
        config = getattr(self, "config", None) or {}
        pad_seconds = 60.0 * sum(_archive_padding(config, show))
        expected_media = max(1.0, float(duration or 0.0) - pad_seconds)
        pending.add(key)
        completion_lock = threading.Lock()
        registered = False
        early_completion = None

        def canceled():
            return (getattr(self, "_closing_application", False)
                    or retry_of is not None and retry_of not in self._catchup_retry_state)

        def on_finish(rec, code):
            nonlocal early_completion
            unusable = IPTVClient._catchup_output_unusable(rec, code)
            with completion_lock:
                if not registered:
                    early_completion = rec, code, unusable
                    return
            self._catchup_download_finished(rec, code, unusable)

        def registered_start(rec, error):
            nonlocal registered
            pending.discard(key)
            if canceled():
                if rec is not None:
                    self.recorder.stop(rec.id, wait=False)
                IPTVClient._recording_work_released(self)
                return
            if error is not None:
                if retry_of is not None:
                    IPTVClient._end_catchup_retry(self, retry_of)
                else:
                    IPTVClient._recording_work_released(self)
                LOG.error("Catch-up download failed to start for %s: %s", url, error)
                message_box(_("Could not start catch-up download:\n{error}").format(error=error),
                            _("Catch-up Download"), wx.OK | wx.ICON_ERROR)
                self._return_to_catchup_after_download(
                    None if show.get("from_schedule") else channel, show.get("start", ""))
                return
            if retry_of is not None:
                self._close_catchup_dialog(retry_of)
                # The budget belongs to the programme, not the recorder id: pass it
                # on so the next failure still counts against the original budget.
                attempts = self._catchup_retry_state.pop(retry_of, None)
                if attempts is not None:
                    self._catchup_retry_state[rec.id] = attempts
            LOG.info(
                "Catch-up download started for %s -> %s",
                url, rec.out_path)
            self._note_recording_started()
            # A modeless progress window replaces the old "download started" box:
            # progress, elapsed, ETA, size and Cancel live there from now on.
            dlg = CatchupDownloadDialog(self, rec, duration=duration,
                                        on_cancel=lambda: self._cancel_catchup_download(rec.id))
            self._catchup_downloads[rec.id] = dlg
            dlg.Show()
            dlg.Raise()

            with completion_lock:
                registered = True
                completed = early_completion
            if completed is not None:
                self._catchup_download_finished(*completed)

        def start():
            rec = None
            error = None
            try:
                if canceled():
                    return
                directory = get_recordings_dir(config)
                if not canceled():
                    rec = self.recorder.start(
                        url, display_name, fmt, headers, directory,
                        key=key,
                        metadata={"catchup": True, "from_schedule": bool(show.get("from_schedule")),
                                  "schedule_padding": show.get("schedule_padding"), "programme_start": show.get("start", ""),
                                  "programme_end": show.get("end", ""),
                                  "channel": dict(channel) if channel else {},
                                  "hls_url": hls_url or url,
                                  "duration": duration,
                                  "expected_media_seconds": expected_media,
                                  "audio_intent": audio_intent},
                        on_finish=on_finish,
                        canceled=canceled,
                        duration=duration,
                        show_stats=True,
                        keep_partial=False,
                        file_time=aired,
                        audio_track=audio_choice[0] if audio_choice else None,
                        audio_track_count=audio_choice[1] if audio_choice else 0,
                        connection_key=single_stream_provider_key(provider_url),
                    )
            except Exception as exc:
                error = exc
            finally:
                wx.CallAfter(registered_start, rec, error)

        try:
            threading.Thread(target=start, name="Catch-up download start", daemon=True).start()
        except RuntimeError as error:
            registered_start(None, error)

    def _cancel_catchup_download(self, rec_id: int):
        """Stop one catch-up download; ffmpeg finalizes the file cleanly."""
        self._catchup_retry_state.pop(rec_id, None)
        timer = self._catchup_retry_timers.pop(rec_id, None)
        if timer is not None:
            timer.cancel()
        self._catchup_downloads.pop(rec_id, None)
        self.recorder.stop(rec_id, wait=False)
        IPTVClient._recording_work_released(self)

    def _end_catchup_retry(self, rec_id: int):
        self._catchup_retry_state.pop(rec_id, None)
        self._close_catchup_dialog(rec_id)
        IPTVClient._recording_work_released(self)

    @staticmethod
    def _catchup_output_unusable(rec, rc):
        if rc != 0 or getattr(rec, "stopped_by_user", False):
            return False
        if getattr(rec, "finalize_timed_out", False):
            return True
        try:
            output = os.stat(rec.out_path)
        except OSError:
            LOG.debug("Archive download output is unavailable: %s", rec.out_path, exc_info=True)
            return True
        return not stat.S_ISREG(output.st_mode) or output.st_size <= 0

    def _catchup_download_finished(self, rec, rc, unusable_output=None):
        """Post the checked recorder result to the UI."""
        if unusable_output is None:
            unusable_output = IPTVClient._catchup_output_unusable(rec, rc)

        def report_failure(message):
            # Only return to this programme if the modal can be shown now.
            shown_now = not self._modal_box_is_open()
            self._show_or_queue_message_box(message, _("Catch-up Download"), wx.OK | wx.ICON_ERROR)
            if shown_now:
                metadata = getattr(rec, "metadata", None) or {}
                self._return_to_catchup_after_download(
                    None if metadata.get("from_schedule") else metadata.get("channel"), metadata.get("programme_start", ""))

        def report(dlg):
            state = getattr(self, "_catchup_retry_state", None)

            def end_attempt():
                if state is not None:
                    state.pop(rec.id, None)

            # A provider closing the connection mid-file makes ffmpeg exit
            # 0 as if the file were complete. Check how much media was
            # really written and route a short transfer into the retry
            # flow instead of reporting a success that is missing minutes.
            truncated = rc == 0 and not unusable_output and self._catchup_download_is_truncated(rec)
            if truncated and self._handle_truncated_catchup_download(rec):
                if dlg is not None:
                    # Keep the window open: it now shows the retry
                    # countdown, and its Cancel button aborts the wait.
                    self._catchup_downloads[rec.id] = dlg
                    attempts = self._catchup_retry_state.get(rec.id, 1)
                    dlg.show_retry_pending(
                        attempts, _CATCHUP_RETRY_MAX_ATTEMPTS,
                        _CATCHUP_RETRY_BASE_DELAY_SECONDS * (2 ** (attempts - 1)))
                return
            if rc == 0:
                end_attempt()
                if dlg is not None:
                    dlg.notify_recording_finished()
                if rec.stopped_by_user:
                    # The partial output was discarded by the recorder: ffmpeg
                    # cannot resume it, so it would only be unplayable junk.
                    shown_now = not self._modal_box_is_open()
                    self._show_or_queue_message_box(
                        _("Download canceled. The incomplete file was discarded."),
                        _("Catch-up Download"), wx.OK | wx.ICON_INFORMATION)
                    if shown_now:
                        metadata = getattr(rec, "metadata", None) or {}
                        self._return_to_catchup_after_download(
                            None if metadata.get("from_schedule") else metadata.get("channel"),
                            metadata.get("programme_start", ""))
                elif unusable_output:
                    report_failure(_("No usable download file was created.\n{path}").format(path=rec.out_path))
                elif truncated:
                    # No retry was scheduled (budget spent): the partial file
                    # was kept, so say what it holds instead of calling it
                    # complete.
                    self._show_or_queue_message_box(
                        _("Download ended early:\n{path}\n\nOnly {written} of {expected} "
                          "arrived before the provider closed the connection. "
                          "The incomplete file was kept.").format(
                              path=rec.out_path,
                              written=format_duration(rec.media_written_seconds),
                              expected=format_duration(
                                  (rec.metadata or {}).get("expected_media_seconds"))),
                        _("Catch-up Download"), wx.OK | wx.ICON_WARNING)
                else:
                    self._show_or_queue_message_box(
                        _("Download complete:\n{path}").format(path=rec.out_path),
                        _("Catch-up Download"), wx.OK | wx.ICON_INFORMATION)
                return
            if rec.stopped_by_user:
                end_attempt()
                if dlg is not None:
                    dlg.notify_recording_finished()
                return
            # Failure: show the error inline in the still-open window first,
            # then decide whether an automatic retry makes sense.
            if dlg is not None:
                dlg.show_failure(rc)
            detail = "\n".join(rec.stderr_tail[-6:]) or self._recording_failure_detail(rec)
            # Providers refuse bursts of downloads with 403s and flaky
            # networks drop connections: retry those a few times with a
            # growing delay instead of making the user start over.
            if self._maybe_retry_catchup_download(
                    rec, rc, channel=rec.metadata.get("channel") or {},
                    show=_catchup_retry_programme(rec.metadata),
                    duration=rec.metadata.get("duration") or 0.0,
                    fmt=rec.fmt):
                if dlg is not None:
                    # Keep the window open: it now shows the error and the
                    # countdown, and its Cancel button aborts the waiting retry.
                    self._catchup_downloads[rec.id] = dlg
                    attempts = self._catchup_retry_state.get(rec.id, 1)
                    dlg.show_retry_pending(
                        attempts, _CATCHUP_RETRY_MAX_ATTEMPTS,
                        _CATCHUP_RETRY_BASE_DELAY_SECONDS * (2 ** (attempts - 1)))
                return
            end_attempt()
            if dlg is not None:
                dlg.notify_recording_finished()
            reason = _ffmpeg_exit_reason(rc)
            if reason:
                message = _("Download failed:\n{path}\n\n{reason}\n\n{detail}").format(
                    path=rec.out_path, reason=reason, detail=detail)
            else:
                message = _("Download failed (code {code}):\n{path}\n\n{detail}").format(
                    code=rc, path=rec.out_path, detail=detail)
            report_failure(message)

        def finish():
            dlg = self._catchup_downloads.pop(rec.id, None)
            if getattr(self, "_suppress_recording_notifications", False):
                return
            try:
                report(dlg)
            finally:
                IPTVClient._recording_work_released(self)

        wx.CallAfter(finish)

    def _maybe_retry_catchup_download(self, rec, rc, *, channel, show, duration, fmt) -> bool:
        """Queue one more attempt for a transient failure; True when scheduled.

        The retry re-runs the whole probe flow (so a fresh direct URL is
        derived - the failed one may be provider-stale), and the progress
        window stays open showing the error and the countdown, where its
        Cancel button can still abort the waiting retry.
        """
        if not _catchup_failure_is_retryable(rc, rec.stderr_tail or [],
                                             stopped_by_user=rec.stopped_by_user):
            return False
        state = getattr(self, "_catchup_retry_state", None)
        if state is None:
            state = self._catchup_retry_state = {}
        attempts = state.get(rec.id, 0)
        if attempts >= _CATCHUP_RETRY_MAX_ATTEMPTS:
            state.pop(rec.id, None)
            return False
        state[rec.id] = attempts + 1
        delay = _CATCHUP_RETRY_BASE_DELAY_SECONDS * (2 ** attempts)
        retry_of = rec.id
        metadata = getattr(rec, "metadata", None) or {}
        hls_url = metadata.get("hls_url") or getattr(rec, "url", "")

        def failed(error):
            if retry_of in self._catchup_retry_state:
                IPTVClient._end_catchup_retry(self, retry_of)
                IPTVClient._report_catchup_preparation_error(self, channel, show, error)

        def retry():
            timer = self._catchup_retry_timers.pop(retry_of, None)
            if timer is not None:
                timer.cancel()
            if getattr(self, "_suppress_recording_notifications", False):
                return  # the app is exiting; do not start new work
            if retry_of not in self._catchup_retry_state:
                return  # Cancel was pressed while this retry was waiting
            LOG.info("Catch-up download retry %d for %s", attempts + 1, rec.title)
            try:
                self._begin_catchup_download(
                    channel, hls_url, rec.title, rec.key, show, duration, fmt,
                    retry_of=retry_of, audio_intent=metadata.get("audio_intent"))
            except Exception as error:
                wx.CallAfter(failed, error)

        try:
            timer = _schedule_retry(retry, delay)
        except RuntimeError:
            state.pop(retry_of, None)
            LOG.exception("Could not schedule the archive download retry")
            return False
        if timer is not None:
            self._catchup_retry_timers[retry_of] = timer
        return True

    def _catchup_download_is_truncated(self, rec) -> bool:
        return recording_outcome.archive_ended_early(rec)

    def _handle_truncated_catchup_download(self, rec) -> bool:
        """Route a truncated-but-clean download into the retry flow.

        Returns True when a retry was scheduled; the caller keeps the progress
        window open so its Cancel button can abort the waiting attempt.
        """
        metadata = rec.metadata or {}
        written = rec.media_written_seconds or 0.0
        expected = metadata.get("expected_media_seconds") or 0.0
        LOG.warning(
            "Catch-up download for %s ended early: ffmpeg wrote %s of the "
            "expected %s (provider closed the connection mid-file). %s",
            rec.title, format_duration(written), format_duration(expected),
            rec.log_path or "No recording log.")
        # Feed the retryability check the fact it cannot see anywhere else:
        # the exit code is a clean 0, so the short transfer is named here.
        rec.stderr_tail = list(rec.stderr_tail or []) + [
            "[error] ffmpeg wrote {written} but the programme is {expected} "
            "long: connection closed mid-file".format(
                written=format_duration(written), expected=format_duration(expected))]
        # A retry starts a new capture with its own destination. Keep the
        # playable part already on disk, even if the retry never completes.
        return self._maybe_retry_catchup_download(
            rec, 0.0, channel=metadata.get("channel") or {},
            show=_catchup_retry_programme(metadata),
            duration=metadata.get("duration") or 0.0,
            fmt=rec.fmt)

    def _close_catchup_dialog(self, rec_id: int):
        """UI thread: close a catch-up progress window, if still open."""
        dlg = self._catchup_downloads.pop(rec_id, None)
        if dlg is not None:
            dlg.notify_recording_finished()

    def show_cast_dialog(self, _event):
        caster = self._ensure_caster()
        if caster.is_connected():
            msg = _("Currently connected to: {device}\n\nDisconnect?").format(
                device=caster.active_device.display_name)
            if message_box(msg, _("Casting"), wx.YES_NO | wx.ICON_QUESTION) == wx.YES:
                # Disconnect in background
                threading.Thread(target=caster.disconnect, daemon=True).start()
            return

        dlg = CastDiscoveryDialog(self, caster)
        if dlg.ShowModal() == wx.ID_OK:
            device = dlg.get_selected_device()
            if device:
                # Connect in background
                def do_connect():
                    try:
                        caster.connect(device)
                        wx.CallAfter(lambda: message_box(_("Connected to {device}").format(device=device.display_name), _("Connected"), wx.OK))
                    except Exception as e:
                        err_msg = str(e)
                        wx.CallAfter(lambda: message_box(_("Failed to connect: {error}").format(error=err_msg), _("Error"), wx.OK | wx.ICON_ERROR))
                
                threading.Thread(target=do_connect, daemon=True).start()
        dlg.Destroy()


    def _get_catchup_programmes(self, channel: Dict[str, str]) -> List[Dict[str, str]]:
        """The catch-up programmes of a channel.

        A database that cannot be read is an error the user has to see, not an
        empty list: the caller reports it as "EPG Not Available".
        """
        db = EPGDatabase(get_db_path(), readonly=True)
        try:
            return db.get_recent_programmes(channel, hours=72, limit=80)
        finally:
            db.close()


class CatchupDownloadDialog(wx.Dialog):
    # F1 inside this window opens the guide at its own section.
    help_topic = "catch-up-downloads"
    """Live progress for one catch-up download.

    ffmpeg reports the media time it has written through periodic stats lines
    in the per-recording log, so a worker samples that log while visible. All
    figures sit in one read-only text field, so a screen reader reads them as
    a single, ordered block (NVDA+B, or the arrow keys inside the field)
    instead of a scattered grid of labels. Pressing Cancel asks for
    confirmation first, because a canceled download cannot be
    resumed. The window is deliberately modeless: the user can keep browsing
    while the download runs. Escape and Alt+F4 only hide it - the download
    carries on - and View > Show Downloads brings it back.
    """

    UPDATE_INTERVAL_MS = 1000
    help_topic = "catch-up-downloads"
    # Destroys itself when the download ends, so F1 help opens over the main window.
    can_host_help = False

    def __init__(self, parent, rec, *, duration: float, on_cancel):
        title = _("Downloading {name}").format(name=rec.title)
        super().__init__(parent, title=title, style=wx.DEFAULT_DIALOG_STYLE)
        self._rec = rec
        self._duration = max(1.0, float(duration))
        self._on_cancel_cb = on_cancel
        from background_tasks import LatestTask

        self._started = time.monotonic()
        self._last_details = self._format_progress_details(None, 0, None, None)
        self._frozen = False  # set once the download has ended (failure/retry)
        self._timer = wx.Timer(self)
        self._progress_worker = LatestTask(wx.CallAfter)
        self._progress_pending = False

        sizer = wx.BoxSizer(wx.VERTICAL)
        self.status_text = wx.StaticText(self, label=_("Preparing download..."))
        self.status_text.Wrap(420)
        sizer.Add(self.status_text, 0, wx.ALL, 12)

        self.gauge = wx.Gauge(self, range=100, size=(-1, 18))
        sizer.Add(self.gauge, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 12)

        # One read-only field instead of a grid of labels: the numbers are
        # announced in a fixed, meaningful order, and stay reviewable at will.
        self.details_field = wx.TextCtrl(
            self, value=self._last_details, size=(-1, 96),
            style=wx.TE_READONLY | wx.TE_MULTILINE | wx.BORDER_NONE)
        sizer.Add(self.details_field, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 12)

        hint = wx.StaticText(self, label=_(
            "Press Escape to hide this window; the download continues. "
            "View > Show Downloads (Ctrl+Shift+D) brings it back."))
        hint.Wrap(420)
        sizer.Add(hint, 0, wx.LEFT | wx.RIGHT, 12)

        # Not wx.ID_CANCEL: that id is what Escape presses, and Escape used to
        # land on "cancel the download?" - a window that could not simply be
        # closed. Escape hides the window now; this button stops the download.
        self.cancel_btn = wx.Button(self, label=_("Cancel"))
        sizer.Add(self.cancel_btn, 0, wx.ALL | wx.ALIGN_CENTER_HORIZONTAL, 12)
        self.SetSizerAndFit(sizer)
        self.CenterOnParent()

        # Every control gets a screen-reader name; labels are static text.
        self.status_text.SetName(_("Download status"))
        self.gauge.SetName(_("Download progress"))
        self.details_field.SetName(_("Download details"))

        self.cancel_btn.Bind(wx.EVT_BUTTON, lambda _evt: self._cancel_download())
        self.Bind(wx.EVT_CLOSE, self._on_close)
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self.Bind(wx.EVT_TIMER, self._on_tick, self._timer)
        self.Bind(wx.EVT_SHOW, self._on_show)
        self.Bind(wx.EVT_WINDOW_DESTROY, self._on_destroy, id=self.GetId())
        _show_on_taskbar(self)

    def _on_show(self, event):
        if event.IsShown() and not self._frozen:
            self._timer.Start(self.UPDATE_INTERVAL_MS)
            self._on_tick(None)
        elif not event.IsShown():
            self._timer.Stop()
            self._progress_worker.cancel()
            self._progress_pending = False
        event.Skip()

    def _on_destroy(self, event):
        self._progress_worker.close()
        event.Skip()

    def Destroy(self):
        # wx can defer native destruction until an idle event.
        self._freeze_progress()
        return super().Destroy()

    def _freeze_progress(self):
        self._frozen = True
        self._timer.Stop()
        self._progress_worker.close()

    def show_failure(self, exit_code: int) -> None:
        """Freeze the live view and show the failure inline (UI thread)."""
        self._freeze_progress()
        self.gauge.SetValue(0)
        self.status_text.SetLabel(_("Download failed (code {code}).").format(code=exit_code))
        lines = [_("ffmpeg exit code: {code}").format(code=exit_code)]
        reason = _ffmpeg_exit_reason(exit_code)
        if reason:
            lines.insert(0, reason)
        first_error = (getattr(self._rec, "first_diagnostic", "")
                       or next(iter(getattr(self._rec, "stderr_tail", ())), ""))
        if first_error:
            lines.append(first_error)
        else:
            lines.append(_("No error details were reported."))
        self.details_field.SetValue("\n".join(lines))

    def show_retry_pending(self, attempt: int, total: int, delay_seconds: float) -> None:
        """Announce an automatic retry; the window stays open for Cancel."""
        self._freeze_progress()
        self.gauge.Pulse()
        self.status_text.SetLabel(_(
            "Download failed - retrying (attempt {attempt} of {total}) "
            "in {seconds} seconds...").format(
                attempt=attempt, total=total, seconds=int(round(delay_seconds))))

    def _on_tick(self, _event):
        if not self or self._frozen or not self.IsShown() or self._progress_pending:
            return
        rec = self._rec
        self._progress_pending = True

        def sample(canceled):
            written = parse_ffmpeg_progress(rec.log_path)
            if not canceled():
                return written, written_size(rec)

        def ready(result, error):
            self._progress_pending = False
            if self and self.IsShown() and not self._frozen:
                if error is not None:
                    LOG.debug("Could not read archive download progress", exc_info=error)
                elif result is not None:
                    self._show_progress(*result)

        try:
            self._progress_worker.submit(sample, ready)
        except RuntimeError as error:
            ready(None, error)

    def _show_progress(self, written, size):
        elapsed = max(0.0, time.monotonic() - self._started)
        self.status_text.SetLabel(_("Downloading {name}").format(name=self._rec.title))
        if written is not None:
            pct = int(round(100.0 * min(written, self._duration) / self._duration))
            self.gauge.SetValue(pct)
            remaining = max(0.0, self._duration - written)
        else:
            self.gauge.Pulse()
            pct = None
            remaining = None
        details = self._format_progress_details(pct, elapsed, remaining, size)
        if details != self._last_details:
            self._last_details = details
            self.details_field.SetValue(details)

    @staticmethod
    def _format_progress_details(pct, elapsed, remaining, size):
        return "\n".join([
            _("Progress: {percent}%").format(percent="--" if pct is None else pct),
            _("Elapsed: {time}").format(time=format_duration(elapsed)),
            _("Time remaining: {time}").format(time=format_duration(remaining)),
            _("Downloaded: {size}").format(size=format_size(size)),
        ])

    def _confirm_cancel(self) -> bool:
        answer = message_box(
            _("Do you really want to cancel this download? "
              "It cannot be resumed afterwards."),
            _("Cancel Download"), wx.YES_NO | wx.ICON_QUESTION)
        return answer == wx.YES

    def _cancel_download(self, confirmed: bool = False):
        if not confirmed and not self._confirm_cancel():
            return
        self._freeze_progress()
        cb, self._on_cancel_cb = self._on_cancel_cb, None
        if cb is not None:
            cb()
        self.Destroy()

    def _on_char_hook(self, event):
        if event.GetKeyCode() == wx.WXK_ESCAPE:
            self.hide_window()
            return
        event.Skip()

    def _on_close(self, event):
        # Alt+F4 and the title bar's close button hide the window and leave
        # the download running. Stopping it is the Cancel button's job, and
        # that asks first. A close that cannot be vetoed is wx tearing the
        # window down (the app is quitting), so let that one through.
        if event.CanVeto():
            event.Veto()
            self.hide_window()
            return
        self._freeze_progress()
        event.Skip()

    def hide_window(self):
        """Hide without cancelling, and hand focus back to the main window."""
        self.Hide()
        parent = self.GetParent()
        if parent:
            try:
                parent.Raise()
            except Exception:
                LOG.debug("CatchupDownloadDialog.hide_window: ignored exception", exc_info=True)

    def reveal(self):
        """Show the window again (hidden or merely behind) and focus it."""
        self.Show()
        self.Raise()
        self.details_field.SetFocus()

    def notify_recording_finished(self):
        """Stop the updates and close the window (finish callback, UI thread)."""
        try:
            self._freeze_progress()
        except Exception:
            LOG.debug("CatchupDownloadDialog.notify_recording_finished: progress stop ignored", exc_info=True)
        try:
            self.Destroy()
        except Exception:
            LOG.debug("CatchupDownloadDialog.notify_recording_finished: ignored exception", exc_info=True)


class RecordingProblemTimesDialog(wx.Dialog):
    """Accessible jump points for warnings and errors in a recording log."""

    help_topic = "recordings"

    def __init__(self, parent, title: str, problems, *, seek=False):
        super().__init__(parent, title=_("Recording Problem Times"),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(wx.StaticText(self, label=title), 0, wx.ALL, 12)

        self.list_box = wx.ListBox(self, style=wx.LB_SINGLE)
        self.list_box.SetName(_("Recording Problem Times"))
        self.positions = []
        self.position_ms = None
        for problem in problems:
            if seek:
                for clock, estimated in problem.get("positions", []):
                    self.list_box.Append(_("{time} (estimated) – {message}").format(time=clock, message=problem["message"])
                                         if estimated else f"{clock} – {problem['message']}")
                    hours, minutes, seconds = map(int, clock.split(":"))
                    self.positions.append((hours * 3600 + minutes * 60 + seconds) * 1000)
            else:
                times = problem.get("jump_times") or problem.get("clock_times") or []
                if times:
                    self.list_box.Append("{times}: {message}".format(times=", ".join(times), message=problem["message"]))
        if not self.list_box.GetCount():
            self.list_box.Append(_("No timed problems were found for this recording.") if seek else
                                 _("No timed problems were found in the newest recording log."))
        self.list_box.SetSelection(0)
        layout.Add(self.list_box, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 12)

        hint = wx.StaticText(self, label=_("Press Enter to play the recording from the selected time.") if seek else _(
            "Open the recorded file in VLC, press Ctrl+T, and enter a listed "
            "time. Times use the file's media clock when FFmpeg reported it; "
            "otherwise they are elapsed recording time and may be slightly "
            "later after an interruption."))
        hint.Wrap(520)
        layout.Add(hint, 0, wx.ALL, 12)

        buttons = wx.StdDialogButtonSizer()
        self.copy_btn = wx.Button(self, label=_("Copy Details"))
        self.copy_btn.Bind(wx.EVT_BUTTON, self._on_copy)
        buttons.AddButton(self.copy_btn)
        close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Close"))
        buttons.AddButton(close_btn)
        if seek and self.positions:
            play = wx.Button(self, id=wx.ID_OK, label=_("Play from This Time"))
            buttons.AddButton(play)
            play.SetDefault()
            play.Bind(wx.EVT_BUTTON, self._choose_position)
            self.list_box.Bind(wx.EVT_LISTBOX_DCLICK, self._choose_position)
            self.list_box.Bind(wx.EVT_CHAR_HOOK, self._position_key)
        else:
            close_btn.SetDefault()
        buttons.Realize()
        layout.Add(buttons, 0, wx.ALIGN_RIGHT | wx.ALL, 12)

        self.SetSizerAndFit(layout)
        self.SetSize((620, 460))
        self.CentreOnParent()
        self.list_box.SetFocus()

    def _position_key(self, event):
        if event.GetKeyCode() in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self._choose_position(event)
        else:
            event.Skip()

    def _choose_position(self, _event):
        index = self.list_box.GetSelection()
        if 0 <= index < len(self.positions):
            self.position_ms = self.positions[index]
            self.EndModal(wx.ID_OK)

    def _on_copy(self, _event):
        if not wx.TheClipboard.Open():
            message_box(_("Could not open the clipboard."),
                        _("Recording Problem Times"), wx.OK | wx.ICON_ERROR,
                        parent=self)
            return
        try:
            wx.TheClipboard.SetData(wx.TextDataObject(
                "\n".join(self.list_box.GetStrings())))
            wx.TheClipboard.Flush()
        finally:
            wx.TheClipboard.Close()


class ScheduledRecordingsDialog(wx.Dialog):
    """Dialog showing all DVR schedule entries.

    Cancel and Delete live in the list's context menu (right-click or the
    keyboard's menu key); Escape and Alt+F4 close the window, so there is no
    Close button.
    """

    help_topic = "scheduled-recordings"

    def __init__(self, parent, scheduler: dvr.DVRScheduler):
        super().__init__(parent, title=_("Scheduled Recordings"), size=(850, 430))
        self.parent_frame = parent
        self.scheduler = scheduler
        self.jobs: List[Dict[str, object]] = []

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Multi-selection makes Ctrl+A useful for clearing a stale schedule.
        # Do not add LC_SINGLE_SEL: it makes Select() silently deselect the
        # preceding row on wxMSW.
        self.list_ctrl = wx.ListCtrl(panel, style=wx.LC_REPORT)
        self.list_ctrl.SetName(_("Scheduled recordings"))
        self.list_ctrl.InsertColumn(0, _("Time"), width=210)
        self.list_ctrl.InsertColumn(1, _("Title"), width=230)
        self.list_ctrl.InsertColumn(2, _("Channel"), width=180)
        self.list_ctrl.InsertColumn(3, _("Status"), width=110)
        self.list_ctrl.InsertColumn(4, _("Format"), width=120)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        refresh_btn = wx.Button(panel, label=_("Refresh"))
        btn_sizer.Add(refresh_btn, 0, wx.RIGHT, 5)

        filters = wx.BoxSizer(wx.HORIZONTAL)
        name = _("Filter by title or channel")
        filters.Add(wx.StaticText(panel, label=name), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
        self.schedule_filter = wx.SearchCtrl(panel)
        self.schedule_filter.SetName(name)
        filters.Add(self.schedule_filter, 1, wx.RIGHT, 8)
        self.schedule_view = wx.Choice(panel, choices=[_("All"), _("Next 7 Days"),
            _("Failed and Partial"), _("Paused Recording Rules")])
        self.schedule_view.SetName(_("Schedule view"))
        self.schedule_view.SetSelection(0)
        filters.Add(self.schedule_view, 0)
        self.schedule_filter.Bind(wx.EVT_TEXT, self._queue_schedule_search)
        self.schedule_view.Bind(wx.EVT_CHOICE, lambda event: self.refresh())
        sizer.Add(filters, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)
        sizer.Add(self.list_ctrl, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(btn_sizer, 0, wx.ALIGN_RIGHT | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        panel.SetSizer(sizer)

        edit_btn = wx.Button(panel, label=_("Edit Times..."))
        btn_sizer.Insert(0, edit_btn, 0, wx.RIGHT, 5)
        edit_btn.Bind(wx.EVT_BUTTON, self._edit_times)
        conflicts_btn = wx.Button(panel, label=_("Recording Conflicts..."))
        btn_sizer.Insert(1, conflicts_btn, 0, wx.RIGHT, 5)
        conflicts_btn.Bind(wx.EVT_BUTTON, self._show_conflicts)
        from recording_edits_ui import review_guide_changes
        review = wx.Button(panel, label=_("Review Guide Changes..."))
        review.Bind(wx.EVT_BUTTON, lambda evt: review_guide_changes(self, parent, self.refresh))
        btn_sizer.Add(review, 0, wx.RIGHT, 5)
        notify = wx.CheckBox(panel, label=_("Notify me of recording time changes after guide updates"))
        notify.SetValue(getattr(parent, "config", {}).get("notify_recording_guide_changes") is True)
        def toggle_notice(event):
            value = notify.GetValue()
            try:
                parent._save_tool_setting("notify_recording_guide_changes", lambda old: value)
            except OSError as error:
                notify.SetValue(not value)
                from personal_tools_ui import error_box
                error_box(self, error)
        notify.Bind(wx.EVT_CHECKBOX, toggle_notice)
        sizer.Insert(1, notify, 0, wx.LEFT | wx.BOTTOM, 10)
        repeat_btn = wx.Button(panel, label=_("Repeat on Weekdays..."))
        btn_sizer.Insert(2, repeat_btn, 0, wx.RIGHT, 5)
        repeat_btn.Bind(wx.EVT_BUTTON, self._edit_weekdays)
        refresh_btn.Bind(wx.EVT_BUTTON, lambda _event: self.refresh())
        _bind_report_list_context_menu(self.list_ctrl, lambda event: self._show_context_menu(keyboard=False, event=event))
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self.Bind(wx.EVT_CLOSE, self._on_close)

        # Fill the list on open: the Refresh button stays for manual updates,
        # but an empty window on a dialog that was never populated reads like
        # "you have no recordings scheduled" even when you do.
        self.refresh()
        self.list_ctrl.SetFocus()

    def _skip_occurrence(self, _event):
        from background_tasks import start_operation
        jobs = self._selected_jobs()
        if len(jobs) != 1:
            return
        job = jobs[0]
        if message_box(_("Skip this occurrence of {title}?").format(title=job.get("display_title") or job.get("title", "")),
                       _("Skip This Occurrence"), wx.YES_NO | wx.NO_DEFAULT | wx.ICON_QUESTION, parent=self) != wx.YES:
            return
        def done(successor, error):
            self.refresh()
            if error:
                message_box(str(error), _("Scheduled Recordings"), wx.OK | wx.ICON_ERROR, parent=self)
            else:
                message_box(_("Next recording: {time}").format(time=self.parent_frame._schedule_window_label(successor)),
                            _("Scheduled Recordings"), wx.OK | wx.ICON_INFORMATION, parent=self)
        start_operation(self, "skip-occurrence",
                        lambda: self.scheduler.skip_occurrence(job["id"], expected_start=job["start_ts"]), done, wx.CallAfter)

    def _recover_archive(self, _event):
        from background_tasks import start_operation
        import programme_reminders
        import recording_limits
        jobs = self._selected_jobs()
        if len(jobs) != 1:
            return
        job = jobs[0]
        owner = self.parent_frame
        channels = owner.all_channels
        def prepare():
            current = self.scheduler.get_job(job["id"])
            if not current or current.get("status") not in {dvr.STATUS_MISSED, dvr.STATUS_FAILED, dvr.STATUS_PARTIAL}:
                raise ValueError(_("Select a missed, failed or partial recording."))
            channel = programme_reminders.resolve_channel(
                {"channel_key": programme_reminders.channel_key(current.get("channel"))}, channels)
            if channel is None:
                raise ValueError(_("Channel Not Found"))
            pre = int(current.get("pre_padding_minutes") or 0)
            post = int(current.get("post_padding_minutes") or 0)
            start = datetime.datetime.fromtimestamp(float(current["start_ts"]) + pre * 60, datetime.timezone.utc)
            end = datetime.datetime.fromtimestamp(float(current["stop_ts"]) - post * 60, datetime.timezone.utc)
            if (end <= start or end >= datetime.datetime.now(datetime.timezone.utc)
                    or not owner._channel_has_catchup(channel) or not owner._within_catchup_window(channel, start)):
                raise ValueError(_("This programme is unavailable in the channel archive."))
            show = dict(current.get("program") or {}, from_schedule=True, schedule_padding=(pre, post),
                        title=current.get("title", ""),
                        start=start.strftime("%Y%m%d%H%M%S"), end=end.strftime("%Y%m%d%H%M%S"))
            recording_limits.check_start(owner.config, channel.get("url", ""), {"channel": channel},
                                         owner.recorder.list_active())
            if IPTVClient._single_stream_provider_busy(owner, channel.get("url", "")):
                raise ValueError(IPTVClient._single_stream_provider_refusal(owner))
            return channel, show, owner._prepare_archive_download(channel, show)
        def ready(result, error):
            if not error and owner.all_channels is not channels:
                error = _("The channel list changed. Try again.")
            if error:
                message_box(str(error), _("Catch-up Download"), wx.OK | wx.ICON_INFORMATION, parent=self)
                return
            channel, show, prepared = result
            try:
                recording_limits.check_start(owner.config, channel.get("url", ""), {"channel": channel},
                                             owner.recorder.list_active())
            except RuntimeError as error:
                message_box(str(error), _("Catch-up Download"), wx.OK | wx.ICON_WARNING, parent=self)
                return
            owner._download_catchup_programme(channel, show, prepared=prepared)
        start_operation(self, "recover-archive", prepare, ready, wx.CallAfter)

    def _edit_weekdays(self, _event=None):
        jobs = self._selected_jobs()
        if len(jobs) != 1 or jobs[0].get('status') != dvr.STATUS_SCHEDULED or jobs[0].get('repeat') == 'series':
            message_box(_("Select one pending recording that is not a series rule."),
                        _("Scheduled Recordings"), wx.OK | wx.ICON_INFORMATION, parent=self)
            return
        from planning_tools_ui import weekdays
        from background_tasks import start_operation
        job = jobs[0]
        days = weekdays(self, job.get('weekdays', []))
        if days is None:
            return
        scheduler = self.parent_frame._ensure_dvr_scheduler()
        def done(_result, error):
            if error:
                message_box(str(error), _("Scheduled Recordings"), wx.OK | wx.ICON_ERROR, parent=self)
            self.refresh()
        start_operation(self, 'repeat-days', lambda: scheduler.set_weekdays(job['id'], days), done, wx.CallAfter)

    def _show_conflicts(self, _event=None):
        jobs = self._selected_jobs()
        if len(jobs) == 1:
            from recording_conflicts_ui import show_conflicts
            show_conflicts(self.parent_frame, copy.deepcopy(jobs[0]))
        else:
            message_box(_("Select a scheduled recording first."), _("Recording Conflicts"),
                        wx.OK | wx.ICON_INFORMATION, parent=self)

    def _edit_times(self, event=None):
        jobs = self._selected_jobs()
        if len(jobs) == 1 and jobs[0]["status"] in {dvr.STATUS_SCHEDULED, dvr.STATUS_RECORDING}:
            self.parent_frame._schedule_by_time(job=copy.deepcopy(jobs[0]))
            self.refresh()
        else:
            message_box(_("Select one pending or running recording to edit its times."),
                        _("Scheduled Recordings"), wx.OK | wx.ICON_INFORMATION, parent=self)

    def _on_char_hook(self, event):
        key = event.GetKeyCode()
        search = getattr(self, "schedule_filter", None)
        focus = wx.Window.FindFocus() if search is not None else None
        if key == wx.WXK_ESCAPE:
            self.Close()
        elif search is not None and key in (ord("F"), ord("f")) and event.ControlDown():
            search.SetFocus()
            search.SelectAll()
        elif search is not None and focus is not None and (focus is search or search.IsDescendant(focus)):
            event.Skip()  # Keep text editing keys inside the search box.
        elif key in (ord("A"), ord("a")) and event.ControlDown():
            self._select_all()
        elif key in (wx.WXK_DELETE, wx.WXK_NUMPAD_DELETE):
            # With no rows there is nothing the user could select or delete;
            # keep either Delete key silent instead of showing an irrelevant
            # information box.
            if self.list_ctrl.GetItemCount():
                self._on_delete_selected(event)
        elif key == wx.WXK_WINDOWS_MENU:
            # The Applications key, not WXK_MENU: that is Alt, so handling it
            # here opened the menu every time the user reached for Alt.
            self._show_context_menu(keyboard=True)
        else:
            event.Skip()

    def _show_context_menu(self, keyboard: bool, event=None):
        pos = wx.DefaultPosition
        if keyboard:
            idx = self.list_ctrl.GetFirstSelected()
            if idx != -1:
                try:
                    rect = self.list_ctrl.GetItemRect(idx)
                    if rect.width or rect.height:
                        pos = self.list_ctrl.ClientToScreen(rect.GetBottomLeft())
                except Exception:
                    LOG.debug("ScheduledRecordingsDialog._show_context_menu: ignored exception", exc_info=True)
        else:
            _context_row_index(self.list_ctrl, event, keep_multi_selection=True)
        menu = wx.Menu()
        refresh_item = menu.Append(wx.ID_ANY, _("Refresh"))
        menu.Bind(wx.EVT_MENU, lambda _event: self.refresh(), refresh_item)
        if self.list_ctrl.GetItemCount():
            menu.AppendSeparator()
            cancel_item = menu.Append(wx.ID_ANY, _("Cancel"))
            menu.Bind(wx.EVT_MENU, self._on_cancel_selected, cancel_item)
            delete_item = menu.Append(wx.ID_ANY, _("Delete") + "\tDel")
            menu.Bind(wx.EVT_MENU, self._on_delete_selected, delete_item)
            jobs = self._selected_jobs()
            if jobs and all(job.get("status") == dvr.STATUS_SCHEDULED and not dvr.paused_occurrence(job)
                            and job.get("start_ts", 0) > time.time() for job in jobs):
                item = menu.Append(wx.ID_ANY, _("Export Selected Recordings to Calendar..."))
                from planning_tools_ui import export_recordings
                menu.Bind(wx.EVT_MENU, lambda event: export_recordings(self, jobs), item)
            if len(jobs) == 1:
                job = jobs[0]
                if job.get("status") == dvr.STATUS_SCHEDULED:
                    from recording_edits_ui import padding_dialog, find_airing
                    item = menu.Append(wx.ID_ANY, _("Padding for This Recording..."))
                    menu.Bind(wx.EVT_MENU, lambda e: padding_dialog(self, self.parent_frame, job, self.refresh), item)
                    item = menu.Append(wx.ID_ANY, _("Find Another Airing..."))
                    menu.Bind(wx.EVT_MENU, lambda e: find_airing(self, self.parent_frame, job, self.refresh), item)
                if ((job.get("repeat") in dvr.TIME_REPEATS and job.get("status") in dvr.ACTIVE_STATUSES)
                        or (job.get("status") != dvr.STATUS_CANCELED and job.get("repeat") == "series")
                        or job.get("series_source")):
                    from planning_tools_ui import pause_rule
                    item = menu.Append(wx.ID_ANY, _("Pause Recording Rule..."))
                    menu.Bind(wx.EVT_MENU, lambda event: pause_rule(self, job), item)
                if job.get("status") == dvr.STATUS_SCHEDULED and job.get("repeat") in dvr.TIME_REPEATS:
                    item = menu.Append(wx.ID_ANY, _("Skip This Occurrence"))
                    menu.Bind(wx.EVT_MENU, self._skip_occurrence, item)
                if job.get("status") in {dvr.STATUS_MISSED, dvr.STATUS_FAILED, dvr.STATUS_PARTIAL}:
                    item = menu.Append(wx.ID_ANY, _("Recover from Channel Archive..."))
                    menu.Bind(wx.EVT_MENU, self._recover_archive, item)
        try:
            self.list_ctrl.PopupMenu(menu, pos)
        finally:
            menu.Destroy()

    def _status_label(self, status: str) -> str:
        labels = {
            dvr.STATUS_SCHEDULED: _("Scheduled"),
            dvr.STATUS_RECORDING: _("Recording"),
            dvr.STATUS_STOPPING: _("Stopping"),
            dvr.STATUS_COMPLETED: _("Completed"),
            dvr.STATUS_PARTIAL: _("Partial"),
            dvr.STATUS_STOPPED: _("Stopped by user"),
            dvr.STATUS_FAILED: _("Failed"),
            dvr.STATUS_MISSED: _("Missed"),
            dvr.STATUS_CANCELED: _("Canceled"),
            dvr.STATUS_SKIPPED: _("Skipped"),
        }
        return labels.get(status, status or "")

    def _queue_schedule_search(self, _event):
        pending = getattr(self, "_schedule_search_timer", None)
        if pending is not None:
            pending.Stop()
        self._schedule_search_timer = wx.CallLater(130, lambda: self and not self.IsBeingDeleted() and self.refresh())

    def refresh(self):
        # Keep the row the user was on, and never take the focus: the dialog is
        # refreshed on every scheduler change, and jumping back to the first
        # row lost the place of a screen-reader user browsing the schedule.
        selected_ids = {str(job.get("id") or "") for job in self._selected_jobs()}
        focused = self.list_ctrl.GetFocusedItem()
        focused_id = str(self.jobs[focused].get("id") or "") if 0 <= focused < len(self.jobs) else ""
        top = self.list_ctrl.GetTopItem()
        top_id = str(self.jobs[top].get("id") or "") if 0 <= top < len(self.jobs) else ""
        self.jobs = self.scheduler.list_jobs(include_done=True)
        if hasattr(self, "schedule_filter"):
            from planning_tools import filter_recording_schedule
            index = self.schedule_view.GetSelection()
            view = ("all", "week", "problems", "paused")[max(0, index)]
            self.jobs = filter_recording_schedule(self.jobs, self.schedule_filter.GetValue(), view, time.time())
        self.list_ctrl.DeleteAllItems()
        for job in self.jobs:
            idx = self.list_ctrl.InsertItem(self.list_ctrl.GetItemCount(), self.parent_frame._schedule_window_label(job))
            self.list_ctrl.SetItem(idx, 1, str(job.get("title") or ""))
            self.list_ctrl.SetItem(idx, 2, str(job.get("channel_name") or ""))
            status = self._status_label(str(job.get("status") or ""))
            if job.get("status") == dvr.STATUS_SCHEDULED and dvr.paused_occurrence(job):
                status = _("Paused")
            self.list_ctrl.SetItem(idx, 3, status)
            self.list_ctrl.SetItem(idx, 4, self.parent_frame._recording_format_label(str(job.get("format") or "")))
            if job.get("status") in {dvr.STATUS_RECORDING, dvr.STATUS_STOPPING}:
                font = self.list_ctrl.GetItemFont(idx)
                font.SetWeight(wx.FONTWEIGHT_BOLD)
                self.list_ctrl.SetItemFont(idx, font)
        if not self.jobs:
            return
        target = 0
        found = False
        for idx, job in enumerate(self.jobs):
            key = str(job.get("id") or "")
            if key in selected_ids:
                self.list_ctrl.Select(idx)
                found = True
            if key == focused_id:
                target = idx
            if key == top_id:
                self.list_ctrl.EnsureVisible(idx)
        if not found:
            self.list_ctrl.Select(target)
        if wx.Window.FindFocus() is self.list_ctrl:
            self.list_ctrl.Focus(target)

    def _selected_job(self) -> Optional[Dict[str, object]]:
        idx = self.list_ctrl.GetFirstSelected()
        if idx == -1 or idx >= len(self.jobs):
            return None
        return self.jobs[idx]

    def _selected_jobs(self) -> List[Dict[str, object]]:
        """Return every selected schedule entry in display order."""
        jobs = []
        idx = self.list_ctrl.GetFirstSelected()
        while idx != -1:
            if idx < len(self.jobs):
                jobs.append(self.jobs[idx])
            idx = self.list_ctrl.GetNextSelected(idx)
        return jobs

    def _select_all(self) -> None:
        for idx in range(self.list_ctrl.GetItemCount()):
            self.list_ctrl.Select(idx)
        if self.list_ctrl.GetItemCount():
            self.list_ctrl.Focus(0)

    def _on_cancel_selected(self, _event):
        job = self._selected_job()
        if not job:
            message_box(_("Select a scheduled recording first."), _("Scheduled Recordings"),
                          wx.OK | wx.ICON_INFORMATION)
            return
        try:
            self.parent_frame._cancel_scheduled_recording(str(job.get("id") or ""))
        except Exception as error:
            message_box(_("The operation failed:\n{error}").format(error=error),
                        _("Scheduled Recordings"), wx.OK | wx.ICON_ERROR, parent=self)
        self.refresh()

    def _on_delete_selected(self, _event):
        jobs = self._selected_jobs()
        if not jobs:
            message_box(_("Select a scheduled recording first."), _("Scheduled Recordings"),
                          wx.OK | wx.ICON_INFORMATION)
            return
        # A one-row schedule is also technically "all" selected, but callers
        # need its title to make an informed deletion decision. The all-items
        # wording is reserved for an actual multi-recording bulk selection.
        if len(jobs) > 1 and len(jobs) == self.list_ctrl.GetItemCount():
            prompt = _("Remove all scheduled recordings from the list?")
        elif len(jobs) > 1:
            prompt = _("Remove the {count} selected scheduled recordings from the list? Recording files will be kept.").format(count=len(jobs))
        else:
            title = str(jobs[0].get("display_title") or jobs[0].get("title") or "")
            prompt = _("Remove scheduled recording '{title}' from the list?").format(title=title)
        if message_box(prompt, _("Scheduled Recordings"),
                       wx.YES_NO | wx.ICON_QUESTION) != wx.YES:
            return
        for job in jobs:
            try:
                if job.get("status") in {dvr.STATUS_RECORDING, dvr.STATUS_STOPPING}:
                    self.parent_frame._cancel_scheduled_recording(str(job.get("id") or ""))
                self.scheduler.delete_job(str(job.get("id") or ""))
            except Exception as error:
                message_box(_("The operation failed:\n{error}").format(error=error),
                            _("Scheduled Recordings"), wx.OK | wx.ICON_ERROR, parent=self)
                break
        self.refresh()

    def _on_close(self, event):
        try:
            self.closed = True
            self.parent_frame._dvr_dialog = None
        except Exception:
            LOG.debug("ScheduledRecordingsDialog._on_close: ignored exception", exc_info=True)
        self.Destroy()


class ChannelEPGDialog(wx.Dialog):
    help_topic = "channel-epg"

    def __init__(self, parent, channel_name: str, programmes: List[Dict[str, str]],
                 schedule_callback=None, channel: Optional[Dict[str, str]] = None, reminder_callback=None):
        super().__init__(parent, title=_("EPG: {channel}").format(channel=channel_name), size=(600, 450))
        self.programmes = []
        self.schedule_callback = schedule_callback
        self.reminder_callback = reminder_callback
        self.channel = channel or {}

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        self.list_label = wx.StaticText(panel, label=_("EPG"))
        self.list_ctrl = wx.ListCtrl(panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.list_ctrl.SetName(_("EPG"))
        self.list_ctrl.InsertColumn(0, _("Time"), width=190)
        self.list_ctrl.InsertColumn(1, _("Title"), width=360)

        now_idx = self._populate_list(programmes)
        if self.programmes:
            # Screen readers announce the selected row, so start on the
            # programme that is airing now instead of always row 0 (issue #3).
            first = now_idx if now_idx != -1 else 0
            self.list_ctrl.Select(first)
            self.list_ctrl.Focus(first)

        # Tab from the list lands here: the description of the highlighted
        # programme, read-only, updated as the selection moves.
        self.description_label = wx.StaticText(panel, label=_("Description"))
        self.description_field = wx.TextCtrl(
            panel, size=(-1, 110), style=wx.TE_READONLY | wx.TE_MULTILINE)
        self.description_field.SetName(_("Episode description"))

        # No buttons: Schedule Recording lives in the row's context menu, and
        # Escape / Alt+F4 close the window, so Close was only a dead Tab stop.
        sizer.Add(self.list_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        sizer.Add(self.list_ctrl, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        sizer.Add(self.description_label, 0, wx.LEFT | wx.RIGHT, 10)
        sizer.Add(self.description_field, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        panel.SetSizer(sizer)
        self.Bind(wx.EVT_CHAR_HOOK, self._on_dialog_key)
        self.SetEscapeId(wx.ID_CANCEL)
        self.list_ctrl.Bind(wx.EVT_LIST_ITEM_SELECTED, lambda _evt: self._update_description())
        self.list_ctrl.Bind(wx.EVT_CHAR_HOOK, self._on_list_key)
        # Right-click / Shift+F10 / Applications key on a programme row.
        _bind_report_list_context_menu(self.list_ctrl, self._show_context_menu)
        self.description_field.Bind(wx.EVT_CHAR_HOOK, self._on_description_key)
        self._update_description()
        
        self.Layout()
        self.CenterOnParent()

    def _populate_list(self, programmes) -> int:
        """Fill the list; returns the index airing now, or -1 (issue #3)."""
        now = datetime.datetime.now(datetime.timezone.utc)
        today = utc_to_local(now).date()
        now_idx = -1
        for prog in programmes:
            try:
                start = datetime.datetime.strptime(prog.get("start", ""), "%Y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc)
                end = datetime.datetime.strptime(prog.get("end", ""), "%Y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc)
                start_local = utc_to_local(start)
                end_local = utc_to_local(end)
                time_str = f"{start_local.strftime('%H:%M')} - {end_local.strftime('%H:%M')}"
                # The guide runs days ahead: date every row that is not today.
                if start_local.date() != today:
                    time_str = f"{start_local.strftime('%Y-%m-%d')} {time_str}"

                is_now = start <= now <= end
                
                idx = self.list_ctrl.InsertItem(self.list_ctrl.GetItemCount(), time_str)
                self.programmes.append(prog)
                self.list_ctrl.SetItem(idx, 1, prog.get("title", ""))
                
                if is_now:
                    # Highlight current program (bold font)
                    font = self.list_ctrl.GetItemFont(idx)
                    font.SetWeight(wx.FONTWEIGHT_BOLD)
                    self.list_ctrl.SetItemFont(idx, font)
                    self.list_ctrl.EnsureVisible(idx)
                    now_idx = idx
            except Exception:
                LOG.debug("ChannelEPGDialog._populate_list: ignored exception", exc_info=True)
        return now_idx

    def _selected_programme(self) -> Optional[Dict[str, str]]:
        idx = self.list_ctrl.GetFirstSelected()
        if idx == -1 or idx >= len(self.programmes):
            return None
        return self.programmes[idx]

    def _on_list_key(self, event):
        if event.GetKeyCode() == wx.WXK_TAB and not event.ShiftDown():
            self.description_field.SetFocus()
            return
        event.Skip()

    def _show_context_menu(self, event=None):
        """Row actions for the highlighted programme, keyboard reachable."""
        if not self.programmes:
            return
        index = _context_row_index(self.list_ctrl, event)
        if index < 0:
            self.list_ctrl.Select(0)
            self.list_ctrl.Focus(0)
        menu = wx.Menu()
        if callable(getattr(self, "reminder_callback", None)):
            reminder_item = menu.Append(wx.ID_ANY, _("Set Reminder..."))
            menu.Bind(wx.EVT_MENU, lambda event: self.reminder_callback(
                self.channel, self._selected_programme()), reminder_item)
        calendar_item = menu.Append(wx.ID_ANY, _("Export to Calendar..."))
        def export_calendar(_event):
            from planning_tools_ui import export_programme
            program = self._selected_programme()
            if program:
                export_programme(self, self.channel, program)
        menu.Bind(wx.EVT_MENU, export_calendar, calendar_item)
        schedule_item = menu.Append(wx.ID_ANY, _("Schedule Recording"))
        schedule_item.Enable(self.schedule_callback is not None)
        menu.Bind(wx.EVT_MENU, self._on_schedule, schedule_item)
        for repeat, label in (("daily", _("Record Daily")),
                              ("weekly", _("Record Weekly")),
                              ("series", _("Record Series"))):
            item = menu.Append(wx.ID_ANY, label)
            item.Enable(self.schedule_callback is not None)
            menu.Bind(wx.EVT_MENU, lambda _evt, value=repeat: self._on_schedule_repeat(value), item)
        pos = wx.DefaultPosition
        index = self.list_ctrl.GetFirstSelected()
        if index != -1:
            try:
                rect = self.list_ctrl.GetItemRect(index)
                if rect.width or rect.height:
                    pos = self.list_ctrl.ClientToScreen(rect.GetBottomLeft())
            except Exception:
                LOG.debug("ChannelEPGDialog._show_context_menu: ignored exception", exc_info=True)
        try:
            self.list_ctrl.PopupMenu(menu, pos)
        finally:
            menu.Destroy()

    def _on_description_key(self, event):
        # Two controls, one ring: Tab either way goes back to the list.
        if event.GetKeyCode() == wx.WXK_TAB:
            self.list_ctrl.SetFocus()
            return
        event.Skip()

    def _on_dialog_key(self, event):
        if event.GetKeyCode() == wx.WXK_ESCAPE:
            self.EndModal(wx.ID_CANCEL)
            return
        event.Skip()

    def _update_description(self):
        prog = self._selected_programme()
        description = (prog.get("description") or "").strip() if prog else ""
        text = description or _("No description available for this programme.")
        if self.description_field.GetValue() != text:
            self.description_field.SetValue(text)

    def _on_schedule(self, _event):
        if not self.schedule_callback:
            return
        prog = self._selected_programme()
        if not prog:
            message_box(_("Select a programme first."), _("Schedule Recording"),
                          wx.OK | wx.ICON_INFORMATION)
            return
        self.schedule_callback(self.channel, prog)

    def _on_schedule_repeat(self, repeat: str) -> None:
        prog = self._selected_programme()
        if prog and self.schedule_callback:
            self.schedule_callback(self.channel, prog, repeat=repeat)

def _install_exception_logging():
    """Send uncaught exceptions to the debug log instead of losing them.

    wxPython routes exceptions raised inside the event loop - including
    wx.CallAfter callbacks fired from worker threads - to ``sys.excepthook``;
    without a hook they only reach stderr, so a crashed dialog callback looks
    like a menu item that silently does nothing. Worker-thread exceptions go
    through ``threading.excepthook`` the same way. Both hooks write to the
    debug log and then delegate to the default hooks so stderr stays intact.
    """
    def ui_hook(exc_type, exc_value, exc_tb):
        LOG.error("Uncaught exception in the UI event loop",
                  exc_info=(exc_type, exc_value, exc_tb))
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    def thread_hook(args):
        name = getattr(args.thread, "name", None) or "unknown"
        LOG.error("Uncaught exception in thread %s", name,
                  exc_info=(args.exc_type, args.exc_value, args.exc_traceback))
        threading.__excepthook__(args)

    sys.excepthook = ui_hook
    threading.excepthook = thread_hook


class _IPTVApp(wx.App):
    def MacReopenApp(self):
        # wx restores iconized windows when the Dock icon is activated. Tray
        # minimization hides the main frame, so run our own restore path for it.
        frame = self.GetTopWindow()
        if (frame and getattr(frame, "tray_icon", None) is not None
                and not frame.IsShown() and not getattr(frame, "_closing_application", False)):
            frame.bring_to_front()
        else:
            super().MacReopenApp()


if __name__ == "__main__":
    set_linux_env()
    # Best-effort early language activation from saved config (the frame re-applies it too).
    try:
        i18n.init_from_config(load_config())
    except Exception:
        LOG.debug("<module>: ignored exception", exc_info=True)
    _install_exception_logging()
    # One copy per user (see single_instance): a second launch brings the
    # running copy - often hidden in the tray by Alt+F4 - to the front instead
    # of starting a second scheduler that fights it for the provider's stream.
    _instance_dir = get_user_config_dir()
    _instance_guard = single_instance.acquire(_instance_dir)
    if _instance_guard is None:
        _handed = single_instance.hand_over(_instance_dir)
        if _handed == "shown":
            LOG.info("Another copy is already running; brought it to the front.")
            sys.exit(single_instance.HANDED_OVER_EXIT_CODE)
        if _handed == "unresponsive":
            LOG.warning("Another copy is running but did not answer the request to show itself.")
            _box_app = wx.App()
            message_box(
                _("{app} is already running, but it did not respond. Wait a moment "
                  "and try again, or close it from the notification area.").format(
                      app=app_meta.APP_DISPLAY_NAME),
                app_meta.APP_DISPLAY_NAME, wx.OK | wx.ICON_WARNING)
            sys.exit(single_instance.HANDED_OVER_EXIT_CODE)
        _instance_guard = _handed  # the other copy was closing; run after all
    single_instance.clear_show_request(_instance_dir)
    app = _IPTVApp()
    app.SetAppName(app_meta.APP_NAME)
    frame = IPTVClient()
    app.SetTopWindow(frame)
    frame.watch_for_show_requests(_instance_dir)
    app.MainLoop()
