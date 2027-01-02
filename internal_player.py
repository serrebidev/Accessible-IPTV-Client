
import logging
import math
import os
import platform
from pathlib import Path
import re
import threading
import time
import urllib.parse
import urllib.request
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Deque, Dict, List, Optional, Sequence, Tuple

import wx

import catchup_direct
from http_headers import normalize_header_name, split_stream_modifiers
from i18n import gettext as _
from modal_guard import message_box, show_modal
import user_guide
import shortcuts
from playback_timer import PlaybackTimer
import playback_resume
from media_navigation_ui import MediaNavigationMixin, SEEK_ACTIONS
from resume_dialogs import choose_resume
import subtitle_cues
import equalizer
import live_announce
from accessible_tools_ui import ChoiceDialog, NumberEntryDialog


def _prime_vlc_search_path() -> None:
    """Make sure libvlc.dll is discoverable before importing python-vlc."""
    candidates = [
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "VideoLAN", "VLC"),
        os.path.join(os.environ.get("ProgramFiles", ""), "VideoLAN", "VLC"),
    ]
    seen = set()
    for path in candidates:
        if not path or path in seen:
            continue
        seen.add(path)
        dll_path = os.path.join(path, "libvlc.dll")
        if os.path.isfile(dll_path):
            try:
                os.add_dll_directory(path)  # type: ignore[attr-defined]
            except Exception:
                # Fallback for older Python: prepend to PATH so ctypes finds it.
                os.environ["PATH"] = f"{path};" + os.environ.get("PATH", "")


_prime_vlc_search_path()

try:
    import vlc  # type: ignore
except Exception as _err:  # pragma: no cover - import guard
    vlc = None  # type: ignore
    _VLC_IMPORT_ERROR = _err
else:
    _VLC_IMPORT_ERROR = None

LOG = logging.getLogger(__name__)

_HLS_ATTR_RE = re.compile(r'([A-Z0-9-]+)=("[^"]*"|[^,]*)')


class InternalPlayerUnavailableError(RuntimeError):
    """Raised when the built-in player cannot be created."""


# The track-matching rules live in audio_tracks, so a recording can use them
# without loading libVLC. Re-exported here for the player and its tests.
from audio_tracks import (  # noqa: E402,F401
    AUDIO_DESCRIPTION_KEYWORDS,
    _AD_KEYWORD_SET,
    _COMPOUND_MATCH_MIN_CHARS,
    _dedupe_keywords,
    active_audio_track_index,
    audio_track_matches,
    audio_track_tokens,
    ordered_preference_keywords,
    preferred_audio_keywords,
    select_preferred_audio_track,
)


_VLC_RUNTIME_PREPARED = False


def _vlc_unavailable_message() -> str:
    return _(
        "VLC is not installed or could not be loaded. "
        "The built-in player needs VLC: install VLC 3.0 or later, then try again."
    )


def _prepare_vlc_runtime() -> None:
    """Ensure python-vlc is ready and libVLC itself actually loads.

    Importing python-vlc succeeds even when libvlc.dll is missing: the
    library is only loaded when an instance is created. Probe that here,
    once, so a missing VLC surfaces as InternalPlayerUnavailableError
    (which the caller turns into a message) instead of a raw OSError
    escaping the player constructor and being swallowed upstream (#143).
    """
    global _VLC_RUNTIME_PREPARED
    if _VLC_RUNTIME_PREPARED:
        return
    if vlc is None:
        detail = _VLC_IMPORT_ERROR or "python-vlc (libVLC) is not installed."
        raise InternalPlayerUnavailableError(str(detail))
    try:
        probe = vlc.Instance("--quiet")
    except Exception as err:
        LOG.warning("libVLC could not be loaded: %s", err)
        raise InternalPlayerUnavailableError(_vlc_unavailable_message()) from err
    if not probe:
        LOG.warning("libVLC instance creation returned no instance.")
        raise InternalPlayerUnavailableError(_vlc_unavailable_message())
    try:
        probe.release()
    except Exception:
        LOG.debug("InternalPlayer: probe instance release failed", exc_info=True)
    _VLC_RUNTIME_PREPARED = True


def _detect_system_http_proxy() -> Optional[str]:
    """Return system HTTP(S) proxy if configured (Windows honours IE settings)."""
    try:
        proxies = urllib.request.getproxies()
    except Exception:
        return None
    for key in ("http", "https"):
        proxy = proxies.get(key)
        if proxy:
            return proxy
    return None


class AudioDeviceDialog(wx.Dialog):
    """Pick one audio output device for the built-in player."""

    help_topic = "audio-output-device"

    def __init__(self, parent, devices, current: str = ""):
        super().__init__(parent, title=_("Audio Output Device"), size=(520, 320))
        self.devices: List[Tuple[str, str]] = [("", _("System default"))]
        seen = {""}
        for device_id, description in devices:
            device_id = str(device_id or "").strip()
            if not device_id or device_id in seen:
                continue
            seen.add(device_id)
            self.devices.append((device_id, str(description or device_id)))

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        hint = wx.StaticText(panel, label=_(
            "Select the audio output device for the built-in player."))
        sizer.Add(hint, 0, wx.ALL, 10)
        devices_label = wx.StaticText(panel, label=_("Audio output devices"))
        sizer.Add(devices_label, 0, wx.LEFT | wx.RIGHT, 10)
        self.listbox = wx.ListBox(panel, style=wx.LB_SINGLE)
        for _device_id, description in self.devices:
            self.listbox.Append(description)
        selected = 0
        for index, (device_id, _description) in enumerate(self.devices):
            if device_id == (current or ""):
                selected = index
                break
        if self.devices:
            self.listbox.SetSelection(selected)
        sizer.Add(self.listbox, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)
        btns = wx.BoxSizer(wx.HORIZONTAL)
        ok_btn = wx.Button(panel, id=wx.ID_OK, label=_("OK"))
        cancel_btn = wx.Button(panel, id=wx.ID_CANCEL, label=_("Cancel"))
        btns.Add(ok_btn, 0, wx.ALL, 5)
        btns.Add(cancel_btn, 0, wx.ALL, 5)
        sizer.Add(btns, 0, wx.ALIGN_RIGHT | wx.ALL, 10)
        panel.SetSizer(sizer)
        self.listbox.SetName(_("Audio output devices"))
        self.listbox.Bind(wx.EVT_LISTBOX_DCLICK, lambda _evt: self.EndModal(wx.ID_OK))
        self.CenterOnParent()

    def get_selection(self) -> str:
        idx = self.listbox.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self.devices):
            return ""
        return self.devices[idx][0]


class EqualizerDialog(wx.Dialog):
    """Accessible multi-band equalizer: native controls only.

    An enable switch, a preset choice, a preamp slider and ten
    band sliders, every one keyboard-operable with a spoken
    name carrying its value ("60 Hz band, 6 decibels"). Arrow
    keys step one decibel. Changes preview live through the
    ``on_preview`` callback; the caller restores the opening
    settings when the dialog is cancelled.
    """

    help_topic = "equalizer"

    def __init__(self, parent, settings, on_preview=None):
        super().__init__(parent, title=_("Equalizer"), size=(520, 680))
        self._settings = equalizer.normalize(settings)
        self._on_preview = on_preview
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        self.enabled_box = wx.CheckBox(panel, label=_("Enable equalizer"))
        self.enabled_box.SetName(_("Enable equalizer"))
        self.enabled_box.SetValue(bool(self._settings["enabled"]))
        sizer.Add(self.enabled_box, 0, wx.ALL, 8)

        preset_label = wx.StaticText(panel, label=_("Preset"))
        sizer.Add(preset_label, 0, wx.LEFT | wx.RIGHT, 8)
        self.preset_choice = wx.Choice(panel)
        for name, _preamp, _bands in equalizer.PRESETS:
            self.preset_choice.Append(_(name))
        self.preset_choice.Append(_(equalizer.CUSTOM_PRESET))
        self.preset_choice.SetName(_("Preset"))
        sizer.Add(self.preset_choice, 0, wx.EXPAND | wx.ALL, 8)

        def make_slider(name, gain):
            # The caption immediately before a slider carries its
            # spoken name on Windows (the slider's own accessible
            # ignores SetName, as with the volume slider), so the
            # caption holds name and value and _sync rewrites it.
            caption = wx.StaticText(
                panel, label=self._slider_name(name, int(gain)))
            sizer.Add(caption, 0, wx.LEFT | wx.RIGHT, 8)
            slider = wx.Slider(panel, value=int(gain), minValue=-20,
                               maxValue=20,
                               style=wx.SL_HORIZONTAL | wx.SL_LABELS)
            slider.SetName(self._slider_name(name, int(gain)))
            sizer.Add(slider, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 8)
            return caption, slider

        self._preamp_name = _("Preamp")
        self.preamp_caption, self.preamp_slider = make_slider(
            self._preamp_name, self._settings["preamp_db"])
        self._band_names = [
            _("{band} band").format(band=equalizer.band_label(frequency))
            for frequency in equalizer.BAND_FREQUENCIES_HZ
        ]
        band_controls = [
            make_slider(name, gain)
            for name, gain in zip(self._band_names, self._settings["bands_db"])
        ]
        self.band_captions = [caption for caption, _s in band_controls]
        self.band_sliders = [slider for _c, slider in band_controls]
        self._preview_failed = False

        self.status_label = wx.StaticText(panel, label=_(
            "Arrow keys adjust the focused slider by one decibel. "
            "Changes preview while you listen."))
        self.status_label.SetName(_("Equalizer status"))
        sizer.Add(self.status_label, 0, wx.ALL, 8)

        btns = wx.BoxSizer(wx.HORIZONTAL)
        self.reset_btn = wx.Button(panel, label=_("Reset"))
        self.reset_btn.SetName(_("Reset"))
        self.ok_btn = wx.Button(panel, id=wx.ID_OK, label=_("OK"))
        self.cancel_btn = wx.Button(panel, id=wx.ID_CANCEL, label=_("Cancel"))
        btns.Add(self.reset_btn, 0, wx.ALL, 5)
        btns.Add(self.ok_btn, 0, wx.ALL, 5)
        btns.Add(self.cancel_btn, 0, wx.ALL, 5)
        sizer.Add(btns, 0, wx.ALIGN_RIGHT | wx.ALL, 8)
        panel.SetSizer(sizer)

        self.enabled_box.Bind(wx.EVT_CHECKBOX, self._on_enabled)
        self.preset_choice.Bind(wx.EVT_CHOICE, self._on_preset)
        self.preamp_slider.Bind(wx.EVT_SLIDER, self._on_preamp)
        for index, slider in enumerate(self.band_sliders):
            slider.Bind(wx.EVT_SLIDER,
                        lambda _evt, i=index: self._on_band(i))
        self.reset_btn.Bind(wx.EVT_BUTTON, self._on_reset)
        # Tab and the slider arrow keys are handled here, not left to
        # the native controls: on macOS a wx slider is not in the key
        # view loop, so Tab from the preset choice never reaches the
        # sliders or the buttons, and a focused slider steps two
        # decibels per arrow press (a twentieth of its range) instead
        # of the one decibel the status line promises.
        self._focus_ring = [self.enabled_box, self.preset_choice,
                            self.preamp_slider, *self.band_sliders,
                            self.reset_btn, self.ok_btn, self.cancel_btn]
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self._sync(preview=False)
        self.CenterOnParent()

    def _on_char_hook(self, event):
        key = event.GetKeyCode()
        focus = wx.Window.FindFocus()
        if key == wx.WXK_TAB and not event.ControlDown() \
                and not event.AltDown():
            ring = self._focus_ring
            if focus in ring:
                index = ring.index(focus)
                index = (index - 1) % len(ring) if event.ShiftDown() \
                    else (index + 1) % len(ring)
            else:
                index = len(ring) - 1 if event.ShiftDown() else 0
            self._focus_control(ring[index])
            return
        sliders = [self.preamp_slider, *self.band_sliders]
        if focus in sliders and not event.HasAnyModifiers():
            delta = {wx.WXK_LEFT: -1, wx.WXK_DOWN: -1,
                     wx.WXK_NUMPAD_LEFT: -1, wx.WXK_NUMPAD_DOWN: -1,
                     wx.WXK_RIGHT: 1, wx.WXK_UP: 1,
                     wx.WXK_NUMPAD_RIGHT: 1, wx.WXK_NUMPAD_UP: 1,
                     wx.WXK_PAGEUP: 5, wx.WXK_PAGEDOWN: -5}.get(key)
            if delta is not None:
                focus.SetValue(max(-20, min(20, focus.GetValue() + delta)))
            elif key == wx.WXK_HOME:
                focus.SetValue(-20)
            elif key == wx.WXK_END:
                focus.SetValue(20)
            else:
                event.Skip()
                return
            if focus == self.preamp_slider:
                self._on_preamp()
            else:
                self._on_band(self.band_sliders.index(focus))
            return
        event.Skip()

    @staticmethod
    def _focus_control(control):
        # wx's SetFocus silently does nothing for a slider on macOS
        # (the NSSlider accepts first responder, wx never asks), so
        # ask the window directly there; everywhere else SetFocus is
        # the whole job.
        if platform.system() == "Darwin" and isinstance(control, wx.Slider):
            try:
                import ctypes
                objc = ctypes.CDLL("/usr/lib/libobjc.A.dylib")
                objc.sel_registerName.restype = ctypes.c_void_p
                objc.objc_msgSend.restype = ctypes.c_void_p
                objc.objc_msgSend.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
                handle = control.GetHandle()
                window = objc.objc_msgSend(
                    handle, objc.sel_registerName(b"window"))
                objc.objc_msgSend.argtypes = [
                    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
                if objc.objc_msgSend(
                        window,
                        objc.sel_registerName(b"makeFirstResponder:"),
                        handle):
                    return
            except Exception:
                LOG.debug("EqualizerDialog._focus_control: "
                          "makeFirstResponder failed", exc_info=True)
        control.SetFocus()

    @staticmethod
    def _slider_name(name, gain):
        return _("{name}, {gain} decibels").format(name=name, gain=gain)

    def get_settings(self):
        return equalizer.normalize(self._settings)

    def _sync(self, preview=True):
        settings = self._settings
        self.enabled_box.SetValue(bool(settings["enabled"]))
        names = [name for name, _p, _b in equalizer.PRESETS]
        index = names.index(settings["preset"]) \
            if settings["preset"] in names else len(names)
        self.preset_choice.SetSelection(index)
        self.preamp_slider.SetValue(int(settings["preamp_db"]))
        preamp_name = self._slider_name(
            self._preamp_name, int(settings["preamp_db"]))
        self.preamp_slider.SetName(preamp_name)
        self.preamp_caption.SetLabel(preamp_name)
        for caption, slider, name, gain in zip(
                self.band_captions, self.band_sliders,
                self._band_names, settings["bands_db"]):
            slider.SetValue(int(gain))
            slider_name = self._slider_name(name, int(gain))
            slider.SetName(slider_name)
            caption.SetLabel(slider_name)
        if preview and self._on_preview is not None:
            applied = self._on_preview(self.get_settings())
            if not applied:
                self.status_label.SetLabel(_(
                    "The player could not apply the equalizer settings; "
                    "they will be saved but not applied."))
                if not self._preview_failed:
                    # Announce the refusal once, not on every step.
                    live_announce.notify(self.status_label)
            else:
                self.status_label.SetLabel(_(
                    "Arrow keys adjust the focused slider by one decibel. "
                    "Changes preview while you listen."))
            self._preview_failed = not applied

    def _on_enabled(self, _event=None):
        self._settings["enabled"] = self.enabled_box.GetValue()
        self._sync()

    def _on_preset(self, _event=None):
        index = self.preset_choice.GetSelection()
        if index >= len(equalizer.PRESETS):
            # Custom is a label, not a curve: put the choice back
            # on the preset the sliders actually show.
            self._sync(preview=False)
        elif 0 <= index < len(equalizer.PRESETS):
            self._settings = equalizer.from_preset(self._settings, index)
            # Choosing a preset means wanting to hear it.
            self._settings["enabled"] = True
            self._sync()

    def _on_preamp(self, _event=None):
        self._settings["preamp_db"] = float(self.preamp_slider.GetValue())
        self._settings["preset"] = equalizer.preset_name(self._settings)
        self._sync()

    def _on_band(self, index):
        bands = list(self._settings["bands_db"])
        bands[index] = float(self.band_sliders[index].GetValue())
        self._settings["bands_db"] = bands
        self._settings["preset"] = equalizer.preset_name(self._settings)
        self._sync()

    def _on_reset(self, _event=None):
        enabled = bool(self._settings["enabled"])
        self._settings = equalizer.default_settings()
        self._settings["enabled"] = enabled
        self._sync()


# Quick start (2026-10-13): a live channel starts once QUICK_START_SECONDS are cached, then
# plays the rest of the buffer as it arrives. Filling must never slow playback down
# (2026-10-17): live TV arrives at real time, so a rate under 1.0 was the only way to grow
# the buffer, and it made speech drag for the sake of a cushion the server can hand over
# itself (a Dispatcharr restreamer starts a client up to eight seconds back). Every provider,
# Dispatcharr included, fills at 1.0 or faster; a restart after a stall opens on the saved
# buffer. The Android app's Cushion.kt paces on the same principle.
QUICK_START_SECONDS = 0.5


class InternalPlayerFrame(MediaNavigationMixin, wx.Frame):
    """Embedded IPTV player with buffering resilience and keyboard controls."""

    help_topic = "built-in-player"
    _HANDLE_CHECK_INTERVAL = 0.1
    # How long the GUI thread waits for the HLS variant probe. The fetch has a
    # two second timeout of its own, and a slow host must not hold the window
    # (and the screen reader) silent for that long.
    _VARIANT_PROBE_WAIT_SECONDS = 0.4
    # How long a quit waits for a close-time libVLC teardown that is still
    # running. Leaking an instance at process exit beats hanging the shutdown.
    _VLC_TEARDOWN_JOIN_SECONDS = 15.0

    def __init__(
        self,
        parent: Optional[wx.Window],
        base_buffer_seconds: float = 0.0,
        max_buffer_seconds: Optional[float] = None,
        variant_max_mbps: Optional[float] = None,
        on_close: Optional[Callable[[], None]] = None,
        on_cast: Optional[Callable[[str, str, Dict[str, object]], None]] = None,
        on_record: Optional[Callable[[], None]] = None,
        preferred_audio_tracks: Optional[Sequence[str]] = None,
        prefer_audio_description: bool = False,
        on_last_track_changed: Optional[Callable[[str], None]] = None,
        last_audio_track: str = "",
        channel_audio_track: str = "",
        audio_output_device: str = "",
        on_audio_device: Optional[Callable[[str], None]] = None,
        equalizer_settings=None,
        on_equalizer: Optional[Callable[[dict], None]] = None,
        announcement_level: int = 2,
        announce_events: Optional[dict] = None,
        shortcut_config: Optional[dict] = None,
        speak_subtitles: bool = False,
        on_speak_subtitles: Optional[Callable[[bool], None]] = None,
        on_cue: Optional[Callable[..., None]] = None,
    ) -> None:
        _prepare_vlc_runtime()
        if vlc is None:
            raise InternalPlayerUnavailableError(_("python-vlc (libVLC) is not available."))
        super().__init__(parent, title=_("Built-in IPTV Player"), size=(960, 540))
        self._on_close_cb = on_close
        self._on_cast_cb = on_cast
        self._on_record_cb = on_record
        self._sleep_countdown = PlaybackTimer()
        self._sleep_call = None
        self._sleep_gain = 1.0
        self._sleep_volume_dirty = False
        self._sleep_fade_seconds = 5
        self._sleep_config = None
        self._sleep_save = None
        self._sleep_fading = False
        self._resume_config = None
        self._resume_save = None
        self._resume_key = ""
        self._resume_start_ms = 0
        self._resume_last_save = 0.0
        self._is_recording = False
        self.announcement_level = max(0, min(3, int(announcement_level)))
        # Per-event switches (options.announce_events): a category set
        # False stays silent in this window too. Missing = on.
        self.announce_events = dict(announce_events) if isinstance(announce_events, dict) else {}
        self._shortcuts = shortcuts.effective(shortcut_config or {}, "player")
        self._speak_subtitles = bool(speak_subtitles)
        self._on_speak_subtitles_cb = on_speak_subtitles
        # Cue sink (issue #45, item 2): when set, active cues are emitted to
        # the shared SubtitleSpeechManager instead of spoken directly.
        self._on_cue_cb = on_cue
        self._subtitle_sink = None
        self._subtitle_source_id = ""
        self._subtitle_file_track = None
        self._subtitle_prior_track_ids = set()
        self._subtitle_last_time = None
        self._subtitle_cues: Sequence[subtitle_cues.Cue] = []
        self._cue_index: Optional[int] = None
        # The cue most recently shown, and where Previous/Next Subtitle review stands.
        self._last_cue_index: Optional[int] = None
        self._review_cue_index: Optional[int] = None
        self._subtitle_generation = 0
        self._allow_close = False
        base_value = self._coerce_seconds(base_buffer_seconds, fallback=0.0)
        self._last_bitrate_mbps: Optional[float] = None
        self._current_url: Optional[str] = None
        self._current_title: str = ""
        self._current_stream_kind: str = "live"
        self._last_resolved_url: Optional[str] = None
        self._current_headers: Dict[str, object] = {}
        self._auto_handle_bound = False
        self._have_handle = False
        self._is_paused = False
        self._destroyed = False
        self._handle_guard = threading.Lock()
        # libVLC teardown state. ``_release_vlc`` is idempotent and may run on
        # a worker thread, so the flag it guards needs a lock of its own.
        self._teardown_guard = threading.Lock()
        self._vlc_released = False
        self._teardown_thread: Optional[threading.Thread] = None
        # libVLC's stop() waits for the old stream to unwind, and that wait
        # grows with the cache: 0.4-0.9 s per channel change at a 6 s buffer,
        # all of it on the GUI thread after Enter. Transport calls run here
        # instead, one at a time, so a one-stream provider still sees the old
        # connection close before the new one opens.
        self._vlc_ops = ThreadPoolExecutor(max_workers=1, thread_name_prefix="VLCControl")
        self._vlc_switch = None
        self._fullscreen = False
        self._volume_value = 100
        self._muted = False
        self._volume_context = ""
        self._volume_remember = None
        self._volume_write = None
        self._volume_pending = None
        self._volume_last_ts = 0.0
        self._volume_ramp = 0
        self._volume_last_dir = 0
        self._manual_stop = False
        self._gave_up = False
        self._vlc_stop = None
        self._pending_restart = False
        self._pending_xtream_refresh = False
        self._reconnect_attempts = 0
        self._max_reconnect_attempts = 6
        self._last_restart_ts = 0.0
        self._last_restart_reason = ""
        self._buffer_step_seconds = 1.0
        self._max_buffer_seconds = self._resolve_max_buffer(max_buffer_seconds, base_value)
        self.base_buffer_seconds = max(0.0, min(base_value, self._max_buffer_seconds))
        self._initial_buffer_seconds = self.base_buffer_seconds
        self._network_cache_fraction = 0.0
        self._min_network_cache_seconds = 0.0
        self._max_network_cache_seconds = 0.0
        self._ts_network_bias = 0.0
        self._xtream_refresh_count = 0
        self._max_xtream_refreshes = 6
        # No media yet: libVLC sits in Opening for as long as a server stays
        # silent, and Dispatcharr stays silent while it fails a channel over
        # through its backup streams (up to its "Channel Initialization
        # Timeout"). Leaving earlier makes it tear the channel down and start
        # again from the first, dead stream, so this waits a little longer.
        self._first_start_buffer_timeout_seconds = 25.0
        # A channel that has not played once this long after it was chosen
        # is reported as offline instead of retried for minutes.
        self._first_play_deadline_seconds = 30.0
        self._first_play_request_ts = 0.0
        self._played_since_request = False
        self._detected_content_ts = False  # True if stream detected as TS via Content-Type
        # True for a Dispatcharr restreamer: it buffers server-side, so the
        # client leaves the saved buffer alone instead of growing a cushion.
        self._dispatcharr = False
        self._refresh_ts_floor()
        self._update_cache_bounds()
        self._last_buffer_seconds: float = self.base_buffer_seconds
        self._variant_max_mbps: Optional[float] = self._sanitize_variant_cap(variant_max_mbps)
        self._last_variant_url: Optional[str] = None
        self._buffering_events: Deque[float] = deque(maxlen=20)
        self._choppy_window_seconds = 60.0
        self._choppy_threshold = 4
        self._choppy_cooldown = 20.0
        self._last_adjust_ts = 0.0
        self._last_state_name: Optional[str] = None
        self._last_position_ms: Optional[int] = None
        self._stall_ticks = 0
        # One playback-health watchdog observes the presentation clock plus
        # libVLC's independent audio/video counters.  A single "anything is
        # moving" timestamp is not enough: audio can keep the VLC clock alive
        # for minutes after video has frozen.
        self._av_last_stats: Optional[Tuple[int, int, int, int, int]] = None
        self._av_last_video_progress_ts: Optional[float] = None
        self._av_last_audio_progress_ts: Optional[float] = None
        self._av_last_network_progress_ts: Optional[float] = None
        self._av_video_progress_samples = 0
        self._av_audio_progress_samples = 0
        self._av_min_progress_samples = 2
        self._av_startup_grace_seconds = 12.0
        self._av_stall_threshold_seconds = 10.0
        self._play_start_monotonic = 0.0
        self._restart_cooldown = 2.0
        self._reconnect_reset_window = 120.0
        self._end_near_threshold_ms = 10_000
        # Sensible defaults for servers that expect browser-like headers.
        self._default_user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/118.0.0.0 Safari/537.36"
        )
        self._default_accept = (
            "application/x-mpegURL,application/vnd.apple.mpegurl,"
            "application/json,text/plain,*/*"
        )
        self._buffer_start_ts: Optional[float] = None
        self._has_seen_playing = False
        self._min_buffer_event_seconds = 1.25

        # Volume throttling state
        self._last_status_prefix = "Idle"        # Audio track selection state
        self._wanted_audio_track_name: Optional[str] = None
        # Slot index of the track chosen for the current channel, or None
        # when the channel has no memory yet. Names drift between
        # connections; the slot usually does not.
        self._audio_track_fallback_index: Optional[int] = None
        # Whether the stream now playing was started with video. Reconnects
        # inherit it so a background channel never pops a video window open.
        self._video_visible = True
        # An audio-only source (a radio station) may carry cover art. Its
        # video track is not the media, so it must not arm the video
        # watchdog: a still cover that decodes twice and then freezes would
        # restart the stream every ten seconds while the audio plays well.
        self._audio_only = False
        self._audio_track_label = ""
        self._audio_reapply_pending = False
        # The track the user last chose by hand (menu, choice control, or cycle
        # hotkey). It leads the match list on every later stream, so one manual
        # pick carries across channels and sessions.
        self._last_manual_audio_track = str(last_audio_track or "").strip()
        # The track this particular channel was last watched with. It is the
        # most specific signal there is - the user picked it while listening to
        # this very channel - so it leads the match list, ahead of the
        # audio-description guesses and the global hand-picked track.
        self._channel_audio_track = str(channel_audio_track or "").strip()
        # Preferred-track state. libVLC does not publish the track list until a
        # moment after playback starts, so the preference is retried for a few
        # timer ticks rather than checked once and abandoned.
        self._on_last_track_changed_cb = on_last_track_changed
        self._preferred_audio_tracks: List[str] = [str(k) for k in (preferred_audio_tracks or [])]
        self._prefer_audio_description = bool(prefer_audio_description)
        self._audio_preference_pending = False
        self._audio_preference_attempts = 0
        self._max_audio_preference_attempts = 20  # ~10s at the 500ms status timer
        # Persisted audio output device (libVLC device id; "" = system default).
        self._audio_output_device = (audio_output_device or "").strip()
        self._on_audio_device_cb = on_audio_device
        # Persisted equalizer settings (equalizer.py); applied to
        # libVLC now and kept across loads, previewed live from
        # the dialog, saved through the callback on OK.
        self._equalizer_settings = equalizer.normalize(equalizer_settings)
        self._on_equalizer_cb = on_equalizer
        self._equalizer_obj = None

        instance_opts = [
            "--quiet",
            "--no-video-title-show",
            "--intf=dummy",
        ]
        try:
            self.instance = vlc.Instance(instance_opts)
        except Exception as err:
            LOG.warning("libVLC rejected tuning flags (%s); retrying with defaults.", err)
            try:
                self.instance = vlc.Instance()
            except Exception as fallback_err:
                LOG.warning("libVLC could not be loaded: %s", fallback_err)
                raise InternalPlayerUnavailableError(
                    _vlc_unavailable_message()) from fallback_err
        if not self.instance:
            raise InternalPlayerUnavailableError(_("Failed to initialise libVLC instance."))
        try:
            self.player = self.instance.media_player_new()
        except Exception as err:
            self.instance.release()
            raise InternalPlayerUnavailableError(_("Failed to initialise media player: {error}").format(error=err)) from err
        if not self.player:
            self.instance.release()
            raise InternalPlayerUnavailableError(_("Could not create libVLC media player object."))
        self._apply_audio_output_device()
        self._equalizer_applied = self._apply_equalizer(
            self._equalizer_settings)

        panel = wx.Panel(self)
        panel.SetBackgroundColour(wx.BLACK)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        self.video_panel = wx.Panel(panel)
        self.video_panel.SetBackgroundColour(wx.BLACK)
        self.video_panel.Bind(wx.EVT_SIZE, self._on_video_panel_resize)
        self.video_panel.Bind(wx.EVT_WINDOW_DESTROY, self._on_video_panel_destroy)
        self.video_panel.Bind(wx.EVT_LEFT_DOWN, self._on_video_panel_click)
        self.video_panel.Bind(wx.EVT_NAVIGATION_KEY, self._on_navigation_key)
        self.video_panel.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)
        self.video_panel.Bind(wx.EVT_MOUSEWHEEL, self._on_mouse_wheel)
        main_sizer.Add(self.video_panel, 1, wx.EXPAND | wx.ALL, 0)

        self.controls_panel = wx.Panel(panel, style=wx.TAB_TRAVERSAL)
        self.controls_panel.SetBackgroundColour(wx.BLACK)
        self.controls_panel.Bind(wx.EVT_MOUSEWHEEL, self._on_mouse_wheel)
        controls = wx.BoxSizer(wx.HORIZONTAL)

        self.play_pause_btn = wx.Button(self.controls_panel, label=_("Pause"))
        self.play_pause_btn.SetName(_("Play or Pause"))
        self.play_pause_btn.Bind(wx.EVT_BUTTON, self._on_toggle_pause)
        self.play_pause_btn.Bind(wx.EVT_NAVIGATION_KEY, self._on_navigation_key)
        self.play_pause_btn.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)

        self.stop_btn = wx.Button(self.controls_panel, label=_("Stop"))
        self.stop_btn.SetName(_("Stop Playback"))
        self.stop_btn.Bind(wx.EVT_BUTTON, lambda evt: self.stop(evt, manual=True))
        self.stop_btn.Bind(wx.EVT_NAVIGATION_KEY, self._on_navigation_key)
        self.stop_btn.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)

        # Record sits right after Stop: starting a recording of what you are
        # already watching should not mean going back to the channel list.
        self.record_btn = wx.Button(self.controls_panel, label=_("Record"))
        self.record_btn.SetName(_("Record"))
        self.record_btn.Bind(wx.EVT_BUTTON, self._on_record)
        self.record_btn.Bind(wx.EVT_NAVIGATION_KEY, self._on_navigation_key)
        self.record_btn.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)

        self.cast_btn = wx.Button(self.controls_panel, label=_("Cast"))
        self.cast_btn.SetName(_("Cast to Device"))
        self.cast_btn.Bind(wx.EVT_BUTTON, self._on_cast)
        self.cast_btn.Bind(wx.EVT_NAVIGATION_KEY, self._on_navigation_key)
        self.cast_btn.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)

        self.fullscreen_btn = wx.Button(self.controls_panel, label=_("Full Screen"))
        self.fullscreen_btn.SetName(_("Toggle Full Screen"))
        self.fullscreen_btn.Bind(wx.EVT_BUTTON, self._on_toggle_fullscreen)
        self.fullscreen_btn.Bind(wx.EVT_NAVIGATION_KEY, self._on_navigation_key)
        self.fullscreen_btn.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)

        self.volume_label = wx.StaticText(self.controls_panel, label=_("Volume"))
        self.volume_slider = wx.Slider(
            self.controls_panel,
            value=self._volume_value,
            minValue=0,
            # libVLC's percent scale runs to 200: quiet streams can be
            # boosted past 100, VLC-style.
            maxValue=200,
            style=wx.SL_HORIZONTAL,
        )
        self.volume_slider.SetName(_("Volume Control"))
        self.volume_slider.Bind(wx.EVT_SLIDER, self._on_volume_slider)
        # The slider's own MSW accessible ignores SetName; the static text
        # created immediately before it carries the "Volume" name to the OS.

        self.audio_track_choice = wx.Choice(self.controls_panel)
        self.audio_track_choice.SetName(_("Choose Audio Track"))
        self.audio_track_choice.Enable(False)
        self.audio_track_choice.Bind(wx.EVT_CHOICE, self._on_audio_track_choice)
        self.audio_track_choice.Bind(wx.EVT_NAVIGATION_KEY, self._on_navigation_key)
        self.audio_track_choice.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)
        self._audio_track_choice_ids: List[int] = []
        self._audio_track_choice_signature: Tuple[Tuple[int, str], ...] = ()
        # F1 on these opens their own guide sections; the rest of the player
        # falls back to the frame's built-in-player topic.
        user_guide.set_help_topic(self.audio_track_choice, "audio-tracks")
        user_guide.set_help_topic(self.record_btn, "recordings")
        user_guide.set_help_topic(self.cast_btn, "casting")

        controls.Add(self.play_pause_btn, 0, wx.ALL, 5)
        controls.Add(self.stop_btn, 0, wx.ALL, 5)
        controls.Add(self.record_btn, 0, wx.ALL, 5)
        controls.Add(self.cast_btn, 0, wx.ALL, 5)
        controls.Add(self.fullscreen_btn, 0, wx.ALL, 5)
        controls.Add(self.volume_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 5)
        # Expand horizontally; avoid mixing ALIGN_* with EXPAND to prevent wx assertions.
        controls.Add(self.volume_slider, 1, wx.ALL | wx.EXPAND, 5)
        controls.Add(self.audio_track_choice, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        controls.AddStretchSpacer(1)
        self.status_label = wx.StaticText(self.controls_panel, label=_("Idle"))
        controls.Add(self.status_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        # Current subtitle cue from a loaded SRT/WebVTT file, for review and speech.
        self.subtitle_label = wx.StaticText(self.controls_panel, label="")
        controls.Add(self.subtitle_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        self.controls_panel.SetSizer(controls)
        self.controls_panel.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)
        main_sizer.Add(self.controls_panel, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 5)

        panel.SetSizer(main_sizer)
        self.SetMinSize((480, 320))
        self.Bind(wx.EVT_CLOSE, self._on_close)
        self.Bind(wx.EVT_CHAR_HOOK, self._on_key_down)

        self._controls_focus_order = [
            self.play_pause_btn,
            self.stop_btn,
            self.record_btn,
            self.cast_btn,
            self.fullscreen_btn,
            self.volume_slider,
            self.audio_track_choice,
        ]

        self._build_menu_bar()

        self._status_timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self._on_timer, self._status_timer)
        self._cue_timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self._on_cue_timer, self._cue_timer)

        wx.CallAfter(self._ensure_player_window)
        wx.CallAfter(self._focus_control_step, True)
        self._update_status_label(_("Idle"))
        if not self._equalizer_applied and \
                equalizer.is_active(self._equalizer_settings):
            # A saved curve libVLC refused at startup is announced,
            # never silently dropped.
            wx.CallAfter(
                lambda: self._update_status_label(
                    self._equalizer_announcement(
                        self._equalizer_settings, applied=False),
                    priority=2))

    def _build_menu_bar(self) -> None:
        menu_bar = wx.MenuBar()

        playback_menu = wx.Menu()
        m_play_pause = playback_menu.Append(wx.ID_ANY, self._shortcut_label(_("Play/Pause"), "play_pause"))
        m_stop = playback_menu.Append(wx.ID_ANY, self._shortcut_label(_("Stop"), "stop"))
        m_sleep = playback_menu.Append(wx.ID_ANY, _("Sleep Timer..."))
        self.mute_item = playback_menu.AppendCheckItem(wx.ID_ANY, self._shortcut_label(_("Mute / Unmute"), "mute"))
        self.Bind(wx.EVT_MENU, lambda event: self.toggle_mute(event), self.mute_item)
        self._add_navigation_menu(playback_menu)
        import session_tools_ui
        m_bookmark = playback_menu.Append(wx.ID_ANY, _("Add Named Bookmark..."))
        m_bookmarks = playback_menu.Append(wx.ID_ANY, _("Named Bookmarks..."))
        self.Bind(wx.EVT_MENU, lambda event: session_tools_ui.add_bookmark(self), m_bookmark)
        self.Bind(wx.EVT_MENU, lambda event: session_tools_ui.show_bookmarks(self), m_bookmarks)
        m_buffer = playback_menu.Append(wx.ID_ANY, _("Local Live Buffer..."))
        m_rewind = playback_menu.Append(wx.ID_ANY, _("Rewind Live TV..."))
        m_save_clip = playback_menu.Append(wx.ID_ANY, _("Save Recent Broadcast..."))
        m_live = playback_menu.Append(wx.ID_ANY, _("Return to Live"))
        self.play_pause_menu_item = m_play_pause
        self.stop_menu_item = m_stop
        self.record_menu_item = playback_menu.Append(wx.ID_ANY, self._shortcut_label(_("Record"), "record"))
        playback_menu.AppendSeparator()
        self.audio_track_menu = wx.Menu()
        self._audio_track_menu_map: Dict[int, int] = {}
        self.Bind(wx.EVT_MENU_OPEN, self._on_any_menu_open)
        self.Bind(wx.EVT_MENU, self._on_audio_track_menu_select)
        audio_track_item = playback_menu.AppendSubMenu(self.audio_track_menu, self._shortcut_label(_("Audio Track"), "audio_track"))
        self.subtitle_menu = wx.Menu()
        self._subtitle_menu_map: Dict[int, int] = {}
        subtitle_item = playback_menu.AppendSubMenu(self.subtitle_menu, self._shortcut_label(_("Subtitles"), "subtitles"))
        m_load_subtitle = playback_menu.Append(wx.ID_ANY, _("Load Subtitle File..."))
        embedded = playback_menu.Append(wx.ID_ANY, _("Read Embedded Subtitle Track..."))
        self.Bind(wx.EVT_MENU, self._read_embedded_track, embedded)
        self.speak_subtitles_item = playback_menu.AppendCheckItem(
            wx.ID_ANY, self._shortcut_label(_("Speak Subtitles"), "speak_subtitles"))
        self.speak_subtitles_item.Check(self._speak_subtitles)
        m_read_subtitle = playback_menu.Append(
            wx.ID_ANY, self._shortcut_label(_("Read Current Subtitle"), "read_subtitle"))
        m_previous_subtitle = playback_menu.Append(
            wx.ID_ANY, self._shortcut_label(_("Previous Subtitle"), "previous_subtitle"))
        m_next_subtitle = playback_menu.Append(
            wx.ID_ANY, self._shortcut_label(_("Next Subtitle"), "next_subtitle"))
        m_audio_device = playback_menu.Append(wx.ID_ANY, _("Audio Output Device...") + "\tD")
        m_equalizer = playback_menu.Append(wx.ID_ANY, _("Equalizer..."))
        playback_menu.AppendSeparator()
        m_cast = playback_menu.Append(wx.ID_ANY, self._shortcut_label(_("Cast..."), "cast"))
        m_full = playback_menu.Append(wx.ID_ANY, self._shortcut_label(_("Toggle Full Screen"), "fullscreen"))
        m_info = playback_menu.Append(wx.ID_ANY, self._shortcut_label(_("What Is Playing"), "what_is_playing"))
        playback_menu.AppendSeparator()
        m_hide = playback_menu.Append(wx.ID_ANY, self._shortcut_label(_("Hide Window"), "hide"))
        m_exit = playback_menu.Append(wx.ID_EXIT, self._shortcut_label(_("Exit Player"), "exit"))

        self.Bind(wx.EVT_MENU, lambda _evt: self._on_toggle_pause(), m_play_pause)
        self.Bind(wx.EVT_MENU, lambda _evt: self.stop(manual=True), m_stop)
        self.Bind(wx.EVT_MENU, self._configure_sleep_timer, m_sleep)
        self.Bind(wx.EVT_MENU, lambda evt: self.GetParent()._configure_live_buffer(), m_buffer)
        self.Bind(wx.EVT_MENU, lambda evt: self.GetParent()._seek_live_buffer(), m_rewind)
        self.Bind(wx.EVT_MENU, lambda evt: self.GetParent()._save_recent_broadcast(), m_save_clip)
        self.Bind(wx.EVT_MENU, lambda evt: self.GetParent()._return_live_buffer(), m_live)
        self.Bind(wx.EVT_MENU, self._on_record, self.record_menu_item)
        self.Bind(wx.EVT_MENU, self._on_audio_device_menu, m_audio_device)
        self.Bind(wx.EVT_MENU, self._on_equalizer_menu, m_equalizer)
        self.Bind(wx.EVT_MENU, self._on_subtitle_menu_select)
        self.Bind(wx.EVT_MENU, self._load_subtitle_file, m_load_subtitle)
        self.Bind(wx.EVT_MENU, lambda _evt: self._toggle_speak_subtitles(), self.speak_subtitles_item)
        self.Bind(wx.EVT_MENU, lambda _evt: self._read_current_subtitle(), m_read_subtitle)
        self.Bind(wx.EVT_MENU, lambda _evt: self._review_subtitle(-1), m_previous_subtitle)
        self.Bind(wx.EVT_MENU, lambda _evt: self._review_subtitle(1), m_next_subtitle)
        self.Bind(wx.EVT_MENU, lambda _evt: self._on_cast(), m_cast)
        self.Bind(wx.EVT_MENU, lambda _evt: self._on_toggle_fullscreen(), m_full)
        self.Bind(wx.EVT_MENU, lambda _evt: self.GetParent()._announce_what_is_playing(), m_info)
        self.Bind(wx.EVT_MENU, lambda _evt: self._hide_player(), m_hide)
        self.Bind(wx.EVT_MENU, lambda _evt: self._exit_player(), m_exit)

        menu_bar.Append(playback_menu, _("&Playback"))
        self.SetMenuBar(menu_bar)
        # F1 on an open Playback menu item opens the guide section about it.
        user_guide.set_menu_help(self, playback_menu, "built-in-player")
        for item, topic in getattr(self, '_navigation_help_items', ()):
            user_guide.set_menu_help(self, item, topic)
        user_guide.set_menu_help(self, audio_track_item, "audio-tracks")
        user_guide.set_menu_help(self, subtitle_item, "built-in-player")
        for item in (m_load_subtitle, embedded, self.speak_subtitles_item,
                     m_read_subtitle, m_previous_subtitle, m_next_subtitle):
            user_guide.set_menu_help(self, item, "subtitle-speech")
        user_guide.set_menu_help(self, m_audio_device, "audio-output-device")
        user_guide.set_menu_help(self, m_equalizer, "equalizer")
        user_guide.set_menu_help(self, m_sleep, "built-in-player")
        for item in (m_buffer, m_rewind, m_live, m_save_clip):
            user_guide.set_menu_help(self, item, "built-in-player")
        user_guide.set_menu_help(self, self.record_menu_item, "recordings")
        user_guide.set_menu_help(self, m_cast, "casting")

    def _shortcut_label(self, label: str, action: str) -> str:
        return label + "\t" + self._shortcuts[action]

    # ------------------------------------------------------------------ audio device
    def _apply_audio_output_device(self) -> None:
        """Point libVLC at the persisted output device, when one is set."""
        device_id = (self._audio_output_device or "").strip()
        if not device_id:
            return
        try:
            self.player.audio_output_device_set(device_id)
        except Exception:
            LOG.debug("InternalPlayerFrame._apply_audio_output_device: ignored exception", exc_info=True)

    def _list_audio_output_devices(self) -> List[Tuple[str, str]]:
        """Every libVLC audio output device, as (id, description) pairs.

        libvlc_audio_output_device_enum returns the head of a linked list, and
        python-vlc hands it over as a raw ctypes pointer. A pointer has no
        __iter__ but does have __getitem__, so ``for item in enumerated`` fell
        back to the old iteration protocol and walked p[0], p[1], p[2]... clean
        off the end of the one struct that is really there. That reads unmapped
        memory and takes the whole process down - opening Audio Output Device
        from the player menu crashed the app rather than raising. Walk .next
        until NULL instead, and release the list afterwards.

        libVLC also hands back ``bytes``, so the ids and descriptions have to be
        decoded: str() on bytes yields "b'...'", which would never match the
        saved device id.
        """
        pairs: List[Tuple[str, str]] = []
        try:
            head = self.player.audio_output_device_enum()
        except Exception:
            LOG.debug("InternalPlayerFrame._list_audio_output_devices: ignored exception", exc_info=True)
            return pairs
        if not head:
            return pairs
        try:
            node = head
            while node:
                entry = node.contents
                device_id = self._decode_track_name(entry.device)
                description = self._decode_track_name(entry.description)
                # The empty id is libVLC's "system default"; the dialog offers
                # its own entry for that, so skip it here.
                if device_id:
                    pairs.append((device_id, description or device_id))
                node = entry.next
        except Exception:
            LOG.debug("InternalPlayerFrame._list_audio_output_devices: ignored exception", exc_info=True)
        finally:
            try:
                vlc.libvlc_audio_output_device_list_release(head)
            except Exception:
                LOG.debug("InternalPlayerFrame._list_audio_output_devices: release failed",
                          exc_info=True)
        return pairs

    def _on_audio_device_menu(self, _event=None) -> None:
        devices = self._list_audio_output_devices()
        if not devices:
            message_box(_("No audio output devices were found."),
                          _("Audio Output Device"), wx.OK | wx.ICON_INFORMATION)
            return
        dlg = AudioDeviceDialog(self, devices, self._audio_output_device)
        try:
            if dlg.ShowModal() == wx.ID_OK:
                device_id = dlg.get_selection()
                if device_id != self._audio_output_device:
                    self._audio_output_device = device_id
                    self._apply_audio_output_device()
                    if self._on_audio_device_cb:
                        try:
                            self._on_audio_device_cb(device_id)
                        except Exception:
                            LOG.debug("InternalPlayerFrame._on_audio_device_menu: callback ignored", exc_info=True)
        finally:
            dlg.Destroy()

    # ------------------------------------------------------------------ equalizer
    def _apply_equalizer(self, settings) -> bool:
        """Set the equalizer on libVLC; False when it cannot.

        Disabled or flat settings detach the equalizer, so a
        flat curve inserts no filter. libVLC keeps the settings
        across loads and applies them live, playing or not, so
        dialog preview and next-channel playback are the same
        call. A python-vlc/libVLC without the equalizer entry
        points returns False and the caller announces it instead
        of claiming success.
        """
        settings = equalizer.normalize(settings)
        try:
            if not equalizer.is_active(settings):
                if self.player.set_equalizer(None) not in (0, None):
                    return False
                self._equalizer_obj = None
                return True
            audio_equalizer = vlc.AudioEqualizer()
            if audio_equalizer.set_preamp(float(settings["preamp_db"])) != 0:
                return False
            for index, gain in enumerate(settings["bands_db"]):
                if audio_equalizer.set_amp_at_index(float(gain), index) != 0:
                    return False
            if self.player.set_equalizer(audio_equalizer) not in (0, None):
                return False
            # Keep the handle alive while it is set on the player.
            self._equalizer_obj = audio_equalizer
            return True
        except Exception:
            LOG.debug("InternalPlayerFrame._apply_equalizer: failed",
                      exc_info=True)
            return False

    def _equalizer_announcement(self, settings, applied: bool,
                                saved: bool = True) -> str:
        if settings["enabled"]:
            text = _("Equalizer on. Preset: {preset}. "
                     "Preamp {preamp} decibels.").format(
                         preset=_(str(settings["preset"])),
                         preamp=int(settings["preamp_db"]))
        else:
            text = _("Equalizer off.")
        if not applied:
            text += " " + _(
                "The player could not apply the equalizer settings.")
        if not saved:
            text += " " + _(
                "The equalizer settings could not be saved.")
        return text

    def _on_equalizer_menu(self, _event=None) -> None:
        original = equalizer.normalize(self._equalizer_settings)
        dlg = EqualizerDialog(self, original,
                              on_preview=self._apply_equalizer)
        try:
            if dlg.ShowModal() == wx.ID_OK:
                settings = dlg.get_settings()
                self._equalizer_settings = settings
                applied = self._apply_equalizer(settings)
                saved = True
                if self._on_equalizer_cb:
                    try:
                        self._on_equalizer_cb(settings)
                    except Exception:
                        saved = False
                        LOG.debug("InternalPlayerFrame._on_equalizer_menu: "
                                  "save failed", exc_info=True)
                self._update_status_label(
                    self._equalizer_announcement(settings, applied,
                                                 saved=saved),
                    priority=2)
            else:
                # Cancel restores the opening settings live;
                # nothing was saved.
                if not self._apply_equalizer(original):
                    self._update_status_label(
                        _("The equalizer settings could not be restored."),
                        priority=2)
        finally:
            dlg.Destroy()

    # ------------------------------------------------------------------ public
    def play(
        self,
        url: str,
        title: Optional[str] = None,
        *,
        stream_kind: Optional[str] = None,
        headers: Optional[Dict[str, object]] = None,
        _retry: bool = False,
        video_visible: bool = True,
        focus_controls: bool = True,
        dispatcharr: bool = False,
        audio_only: bool = False,
    ) -> None:
        """Start playback of the given URL with buffering and recovery hooks.

        ``focus_controls`` is false for automatic source hand-offs, such as
        switching between a recording relay and the provider. Those hand-offs
        can finish while a modal status box is being read; moving focus then
        strands screen readers on the disabled player behind that box.

        ``dispatcharr`` marks a stream from a Dispatcharr restreamer, which
        buffers server-side: the client never raises its cache for one (see
        ``_schedule_restart``). Reconnects keep the flag of the stream they are
        reopening.
        """
        if self._destroyed:
            raise InternalPlayerUnavailableError(_("Player window has been destroyed."))
        if not url:
            raise InternalPlayerUnavailableError(_("No stream URL provided."))
        requested = None
        if not _retry and getattr(self, "_resume_prepared", None) is not None:
            requested = getattr(self, "_explicit_recording_start_ms", None)
            self._resume_key, self._resume_start_ms, self._resume_metadata = self._resume_prepared
            self._resume_store = getattr(self, "_resume_prepared_store", "playback_bookmarks")
            self._resume_prepared = None
            self._has_seen_playing = False
            self._resume_last_save = time.monotonic()
        # Armed first: resolving the new stream can take a while, and a switch
        # already queued must see that it has been replaced.
        self._vlc_generation = generation = getattr(self, "_vlc_generation", 0) + 1
        if not _retry:
            self._explicit_recording_start_ms = None
            self._recording_seek_when_ready = ((generation, requested, time.monotonic() + 30)
                                               if requested is not None and requested > 0 else None)
            self._subtitle_timing_ms = 0
            self._audio_delay_ms = 0
        self._subtitle_timing_pending = True

        if _retry:
            self._manual_stop = False
            if stream_kind is None:
                stream_kind = self._current_stream_kind
            # A reconnect must keep the video off if the stream was started with
            # it off. The restart paths cannot pass video_visible (they only know
            # the URL), and the parameter defaults to True, so without this a
            # channel playing in the background would come back with video
            # enabled and libVLC would spawn its own "VLC (Direct3D11 output)"
            # window over the app.
            video_visible = self._video_visible
            # Re-apply a previously chosen audio track once the stream resumes.
            self._audio_reapply_pending = bool(self._wanted_audio_track_name)
        else:
            # A new stream is playback the user asked for: an earlier Stop no
            # longer applies. Left set, it silently switched off every
            # reconnect for whatever was played next.
            self._manual_stop = False
            self._reconnect_attempts = 0
            self._xtream_refresh_count = 0
            self._last_restart_reason = ""
            self._gave_up = False
            self._first_play_request_ts = time.monotonic()
            self._played_since_request = False
            self._video_visible = bool(video_visible)
            self._audio_only = bool(audio_only)
            self._dispatcharr = bool(dispatcharr)
            self._begin_new_stream_audio_state()
            # Retry adjustments belong to this stream, not every later channel.
            if hasattr(self, "_initial_buffer_seconds"):
                self.base_buffer_seconds = self._initial_buffer_seconds
                self._refresh_ts_floor()
                self._update_cache_bounds()
        if stream_kind is None:
            stream_kind = "live"
        self._current_stream_kind = stream_kind

        header_payload = headers if headers is not None else (self._current_headers if _retry else None)
        base_url, merged_headers = self._normalise_stream_url(url, header_payload)
        self._current_headers = merged_headers
        self._current_url = base_url
        self._current_title = title or "IPTV Stream"
        self._play_start_monotonic = time.monotonic()
        self._pending_restart = False
        self._pending_xtream_refresh = False
        self._buffering_events.clear()
        self._last_state_name = None
        self._last_position_ms = None
        self._stall_ticks = 0
        self._reset_av_watchdog()
        self._buffer_start_ts = None
        self._has_seen_playing = False
        if not _retry:
            # A reconnect reopens the same URL, so it keeps what detection
            # found. Clearing it here flipped Dispatcharr's extensionless
            # /live/U/P/ID streams out of the TS rollover path after the
            # first refresh, and every later drop then burned retries.
            self._detected_content_ts = False

        LOG.info("Playing URL: %s (title=%s, retry=%s)", base_url, title, _retry)
        self.SetTitle(_("{title} - Built-in Player").format(title=self._current_title))
        playback_url, variant_bitrate = self._resolve_stream_url(base_url, headers=merged_headers)
        self._last_resolved_url = playback_url
        LOG.debug("Resolved playback URL: %s (variant_bitrate=%s)", playback_url, variant_bitrate)
        
        # Detect content type based on URL patterns (fast, no network call)
        if not _retry:
            self._detect_stream_content_type(playback_url, headers=merged_headers)
        
        # A normal TS segment rollover is a fresh live connection, not a stall.
        # Reusing the full recovery cache here can add the default 25 s of delay.
        self._quick_start = stream_kind == "live" and (
            not _retry or self._last_restart_reason == "xtream segment rollover"
        )
        target_buffer, cache_profile, bitrate = self._compute_buffer_profile(
            playback_url, bitrate_hint=variant_bitrate, headers=merged_headers
        )
        LOG.debug("Buffer profile: target=%.1fs, bitrate=%s Mbps", target_buffer, bitrate)
        self._last_buffer_seconds = target_buffer
        self._last_bitrate_mbps = bitrate

        media = self.instance.media_new(playback_url)
        reset_recording_rate = (not _retry or stream_kind == 'live') and getattr(self, '_local_playback_rate', 1.0) != 1.0
        if reset_recording_rate:
            media.add_option(':rate=1.0')
        resume_ms = getattr(self, "_resume_start_ms", 0)
        if resume_ms and self._current_stream_kind == "vod":
            media.add_option(":start-time={:.3f}".format(resume_ms / 1000))
        self._apply_cache_options(media, cache_profile)
        self._apply_stream_headers(media, merged_headers)
        if not video_visible:
            media.add_option(":no-video")
            media.add_option(":vout=dummy")
            media.add_option(":intf=dummy")
        self._set_subtitle_cues([])
        if video_visible:
            self._ensure_player_window()
        else:
            # Prevent libVLC from auto-spawning a video window
            try:
                self.player.set_nsobject(None)  # macOS
            except Exception:
                LOG.debug("InternalPlayerFrame.play: ignored exception", exc_info=True)
            try:
                self.player.set_hwnd(0)  # Windows
            except Exception:
                LOG.debug("InternalPlayerFrame.play: ignored exception", exc_info=True)
            try:
                self.player.set_xwindow(0)  # Linux
            except Exception:
                LOG.debug("InternalPlayerFrame.play: ignored exception", exc_info=True)
        player = self.player

        def switch() -> None:
            if generation != self._vlc_generation:
                return  # a newer channel replaced this one before it opened
            try:
                player.stop()
            except Exception:
                LOG.debug("InternalPlayerFrame.play: ignored exception", exc_info=True)
            if generation != self._vlc_generation:
                return  # replaced while the old stream was unwinding
            # A stream-type probe that just left this server may still hold the
            # provider connection this channel needs (see note_media_released).
            deadline = time.monotonic() + catchup_direct.media_settle_remaining(playback_url)
            while time.monotonic() < deadline:
                if generation != self._vlc_generation:
                    return
                time.sleep(0.1)
            try:
                player.set_media(media)
                if reset_recording_rate:
                    self._reset_recording_speed()
                self._apply_audio_output_device()
                result = player.play()
                if result == -1:
                    raise RuntimeError(_("Playback Error"))
            except Exception as err:
                queue = getattr(self, "_recording_queue", None)
                ticket = getattr(self, "_recording_queue_ticket", None)
                if ticket is not None and queue is not None:
                    wx.CallAfter(InternalPlayerFrame._fail_queued_recording, self, queue, generation, ticket, str(err))
                LOG.error("Could not start playback: %s", err)
                wx.CallAfter(self._update_status_label,
                             _("Could not start playback: {error}").format(error=err), priority=1)

        self._vlc_switch = self._vlc_call(switch)
        self._is_paused = False
        self.play_pause_btn.SetLabel(_("Pause"))
        self._schedule_volume_apply()
        self._status_timer.Start(500)
        self._update_status_label(_("Buffering..."))
        LOG.debug("Playback initiated, timer started")
        
        # Ensure focus returns to the controls for screen readers
        if video_visible and focus_controls:
            wx.CallAfter(self.play_pause_btn.SetFocus)

    def stop(self, _evt: Optional[wx.Event] = None, manual: bool = False):
        """Stop playback. Returns a future that is done once libVLC has really
        let go of the stream (None when it already has): a hand-off to another
        connection on a one-stream provider waits on it, off the GUI thread."""
        if getattr(self, "_resume_config", None) is not None:
            self._save_resume_checkpoint(force=True)
        manual_stop = manual or (_evt is not None)
        cancel_request = getattr(self, '_cancel_requested_stream', None)
        if manual_stop and cancel_request is not None:
            cancel_request()
        cancel = getattr(self, '_cancel_sleep_timer', None)
        if manual_stop and callable(cancel) and not getattr(self, '_buffer_transition', False):
            cancel()
        close_buffer = getattr(self, '_on_buffer_stop', None)
        if manual_stop and callable(close_buffer) and not getattr(self, '_buffer_transition', False):
            close_buffer()
        queue = getattr(self, "_recording_queue", None)
        if manual_stop and queue is not None and queue.playing:
            queue.stop()
        if manual_stop and self._gave_up:
            return self._vlc_stop
        if manual_stop:
            self._manual_stop = True
            self._reconnect_attempts = 0
            self._last_restart_reason = ""
            self._gave_up = False
        self._pending_restart = False
        self._status_timer.Stop()
        self._set_subtitle_cues([])
        # A switch still opening must not connect after Stop.
        self._vlc_generation = getattr(self, "_vlc_generation", 0) + 1
        stopped = self._vlc_stop = self._vlc_call(self.player.stop)
        self._is_paused = True
        self._has_seen_playing = False
        self.play_pause_btn.SetLabel(_("Play"))
        self._update_status_label(_("Stopped"), priority=2)
        return stopped

    # ---------------------------------------------------------------- internal
    def _vlc_call(self, fn):
        """Run a libVLC transport call on the control thread, in order.

        Inline when there is no control thread (test stubs) or it has shut
        down (teardown has already stopped the player). Never raises.
        """
        def run() -> None:
            try:
                fn()
            except Exception:
                LOG.debug("InternalPlayerFrame._vlc_call: ignored exception", exc_info=True)

        ops = getattr(self, "_vlc_ops", None)
        if ops is not None:
            try:
                return ops.submit(run)
            except RuntimeError:
                return None
        run()
        return None

    def _apply_cache_options(self, media: "vlc.Media", profile: dict) -> None:
        media.add_option(":http-reconnect=true")
        media.add_option(":rtsp-tcp")

        is_live = self._current_stream_kind == "live"
        if is_live:
            # Live: allow VLC to drop/skip late frames so playback stays
            # in sync with real-time instead of accumulating a growing delay.
            # Tolerate reasonable clock jitter from internet delivery.
            media.add_option(":clock-jitter=1500")
        else:
            # VOD / catch-up: preserve every frame for smooth playback.
            media.add_option(":clock-jitter=0")
            media.add_option(":clock-synchro=0")
            media.add_option(":drop-late-frames=0")
            media.add_option(":skip-frames=0")

        proxy_url = _detect_system_http_proxy()
        if proxy_url:
            media.add_option(f":http-proxy={proxy_url}")

        media.add_option(f":network-caching={profile['network_ms']}")
        media.add_option(f":live-caching={profile['live_ms']}")
        media.add_option(f":file-caching={profile['file_ms']}")
        media.add_option(f":disc-caching={profile['disc_ms']}")

        if profile.get("demux_read_ahead"):
            media.add_option(f":demux-read-ahead={profile['demux_read_ahead']}")
        if profile.get("adaptive_cache"):
            media.add_option(":adaptive-use-access=1")

    # ---------------------------------------------------------------- helpers
    def _normalise_stream_url(
        self, url: str, header_overrides: Optional[Dict[str, object]]
    ) -> Tuple[str, Dict[str, object]]:
        base, parsed_headers = self._parse_stream_modifiers(url)
        merged: Dict[str, object] = {}
        if parsed_headers:
            merged.update(parsed_headers)
        if header_overrides:
            for key, value in header_overrides.items():
                if key == "_extra":
                    if value:
                        merged.setdefault("_extra", [])
                        merged["_extra"] += [v for v in value if v]
                elif value:
                    merged[key.lower()] = value
        merged["_extra"] = self._dedupe_headers_list(merged.get("_extra"))
        return base, merged

    def _parse_stream_modifiers(self, url: str) -> Tuple[str, Dict[str, object]]:
        # Shared with the catch-up downloader, which has to strip the same tail
        # before it can probe or hand the URL to ffmpeg.
        return split_stream_modifiers(url)

    @staticmethod
    def _normalize_header_name(key: str) -> str:
        return normalize_header_name(key)

    @staticmethod
    def _dedupe_headers_list(headers: Optional[List[str]]) -> List[str]:
        if not headers:
            return []
        seen = set()
        deduped: List[str] = []
        for hdr in headers:
            if not hdr:
                continue
            prefix = hdr.split(":", 1)[0].strip().lower() if ":" in hdr else hdr.lower()
            if prefix in seen:
                continue
            seen.add(prefix)
            deduped.append(hdr)
        return deduped

    def _apply_stream_headers(self, media: "vlc.Media", headers: Dict[str, object]) -> None:
        # Always send browser-like defaults to reduce CDN disconnects.
        ua = (headers or {}).get("user-agent") or self._default_user_agent
        media.add_option(f":http-user-agent={ua}")

        ref = headers.get("referer") if headers else None
        if ref:
            media.add_option(f":http-referrer={ref}")
        cookie = headers.get("cookie") if headers else None
        if cookie:
            media.add_option(f":http-cookie={cookie}")
        origin = headers.get("origin") if headers else None
        if origin:
            media.add_option(f":http-header=Origin: {origin}")
        auth = headers.get("authorization") if headers else None
        if auth:
            media.add_option(f":http-header=Authorization: {auth}")
        accept = (headers or {}).get("accept") or self._default_accept
        if accept:
            media.add_option(f":http-header=Accept: {accept}")
        xff = headers.get("x-forwarded-for") if headers else None
        if xff:
            media.add_option(f":http-header=X-Forwarded-For: {xff}")
        range_header = headers.get("range") if headers else None
        if range_header:
            media.add_option(f":http-header=Range: {range_header}")
        extras = headers.get("_extra") if headers else None
        if isinstance(extras, list):
            for hdr in extras:
                media.add_option(f":http-header={hdr}")

    def _request_headers(self, headers: Optional[Dict[str, object]], *, include_accept: bool = True) -> dict:
        req_headers: Dict[str, str] = {}
        ua = (headers or {}).get("user-agent") or self._default_user_agent
        req_headers["User-Agent"] = str(ua)
        if include_accept:
            req_headers["Accept"] = str((headers or {}).get("accept") or self._default_accept)
        if headers:
            ref = headers.get("referer")
            if ref:
                req_headers["Referer"] = str(ref)
            origin = headers.get("origin")
            if origin:
                req_headers["Origin"] = str(origin)
            cookie = headers.get("cookie")
            if cookie:
                req_headers["Cookie"] = str(cookie)
            auth = headers.get("authorization")
            if auth:
                req_headers["Authorization"] = str(auth)
            extras = headers.get("_extra")
            if isinstance(extras, list):
                for hdr in extras:
                    if ":" not in str(hdr):
                        continue
                    name, val = str(hdr).split(":", 1)
                    name = name.strip()
                    val = val.strip()
                    if name and val and name not in req_headers:
                        req_headers[name] = val
        return req_headers

    @staticmethod
    def _coerce_seconds(value: Optional[float], *, fallback: float) -> float:
        try:
            coerced = float(value) if value is not None else float(fallback)
        except Exception:
            coerced = float(fallback)
        return max(0.0, coerced)

    def _resolve_max_buffer(self, supplied: Optional[float], base_value: float) -> float:
        raw_max = self._coerce_seconds(supplied if supplied is not None else 30.0, fallback=30.0)
        if raw_max < 0.0:
            raw_max = 0.0
        resolved = raw_max
        if resolved < base_value:
            return base_value
        return resolved

    def apply_buffer_settings(self, settings) -> None:
        """Take changed buffering settings; the next stream opens with them."""
        self._max_buffer_seconds = self._resolve_max_buffer(
            settings.max_buffer_seconds, settings.base_buffer_seconds)
        self._initial_buffer_seconds = settings.base_buffer_seconds
        self._variant_max_mbps = self._sanitize_variant_cap(settings.variant_max_mbps)

    def _update_cache_bounds(self) -> None:
        self._max_network_cache_seconds = self._max_buffer_seconds
        self._min_network_cache_seconds = self.base_buffer_seconds

    def _refresh_ts_floor(self) -> None:
        self._ts_buffer_floor = min(self._max_buffer_seconds, self.base_buffer_seconds)

    @staticmethod
    def _sanitize_variant_cap(value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        try:
            cap = float(value)
        except Exception:
            return None
        if cap <= 0:
            return None
        return max(0.25, cap)

    @staticmethod
    def _is_linear_ts(url: str) -> bool:
        if not url:
            return False
        lower = url.lower()
        if ".ts?" in lower or lower.endswith(".ts"):
            return True
        parsed = urllib.parse.urlparse(url)
        path = parsed.path.lower() if parsed.path else ""
        if path.endswith(".ts"):
            return True
        return False

    @staticmethod
    def _strip_stream_modifiers(url: str) -> str:
        if not url:
            return ""
        base, _, _ = url.partition("|")
        return base.strip()

    def _looks_like_xtream_live_ts(self) -> bool:
        """Check if current stream looks like an Xtream-style live TS stream.
        
        Returns True if:
        - URL matches Xtream pattern with .ts extension, OR
        - Content-Type was detected as video/mp2t (MPEG-TS)
        """
        target = self._strip_stream_modifiers(self._last_resolved_url or self._current_url or "")
        if self._looks_like_xtream_live_ts_url(target):
            return True
        # Also check if we detected TS via content-type (for URLs without .ts extension)
        if self._detected_content_ts and self._current_stream_kind == "live":
            # Check it's not a known non-live pattern
            lower = target.lower()
            if any(token in lower for token in ("/timeshift/", "/movie/", "/series/", "/archive/", "catchup", "recording")):
                return False
            return True
        return False

    @staticmethod
    def _looks_like_xtream_live_ts_url(url: str) -> bool:
        if not url:
            return False
        if not InternalPlayerFrame._is_linear_ts(url):
            return False
        lower = url.lower()
        if any(token in lower for token in ("/timeshift/", "/movie/", "/series/", "/archive/", "catchup", "recording")):
            return False
        parsed = urllib.parse.urlparse(url)
        parts = [part for part in (parsed.path or "").split("/") if part]
        if len(parts) < 3:
            return False
        stem = parts[-1].rsplit(".", 1)[0]
        if stem.isdigit():
            return True
        if len(parts) >= 4 and parts[-2].isdigit():
            return True
        return False

    def _restart_expected_xtream_live(self) -> bool:
        if (
            self._destroyed
            or self._manual_stop
            or self._gave_up
            or not self._current_url
            or self._current_stream_kind != "live"
            or not self._looks_like_xtream_live_ts()
            # A connection that never played did not roll over; it failed to
            # open (Dispatcharr answers 503 "Channel is stopping, retry
            # shortly"). That belongs to the backed-off reconnect budget, not
            # to six instant refreshes that hammer the server and give up.
            or not self._has_seen_playing
        ):
            self._pending_xtream_refresh = False
            return False
        if self._pending_restart:
            return True
        # A genuinely dead live channel would otherwise refresh forever without
        # ever consuming the reconnect budget. Cap consecutive refreshes.
        if self._xtream_refresh_count >= self._max_xtream_refreshes:
            self._pending_xtream_refresh = False
            self._gave_up = True
            self._manual_stop = True
            self._current_url = None
            # Invalidate control-thread work that could still start this stream.
            self._vlc_generation = getattr(self, "_vlc_generation", 0) + 1
            self._vlc_stop = self._vlc_call(self.player.stop)
            wx.CallAfter(
                self._notify_box,
                _("Stream disconnected. The stream may be offline or experiencing issues.")
                + "\n\n" + _("Please try another channel or try again later."),
                _("Stream Lost"),
                wx.OK | wx.ICON_WARNING,
            )
            self._update_status_label(_("Stream lost"), priority=1)
            return False
        self._xtream_refresh_count += 1
        self._pending_restart = True
        self._pending_xtream_refresh = True
        self._last_restart_reason = "xtream segment rollover"
        self._last_restart_ts = time.monotonic()
        LOG.info("Xtream TS segment ended; refreshing stream without consuming retries.")
        self._update_status_label(_("Refreshing stream..."), priority=2)
        generation = getattr(self, "_vlc_generation", 0)

        def _do_restart() -> None:
            if generation != getattr(self, "_vlc_generation", 0):
                return  # a newer play() or stop() owns the player now
            self._pending_restart = False
            self._pending_xtream_refresh = False
            if self._destroyed or self._manual_stop or not self._current_url:
                return
            try:
                self.play(
                    self._current_url,
                    self._current_title,
                    stream_kind=self._current_stream_kind,
                    _retry=True,
                )
            except Exception as err:
                LOG.error("Xtream stream refresh failed: %s", err)

        wx.CallLater(200, _do_restart)
        return True

    def _resolve_stream_url(self, url: str, headers: Optional[Dict[str, object]] = None) -> Tuple[str, Optional[float]]:
        if url == getattr(self, '_buffer_owned_url', None):
            self._last_variant_url = None
            return url, None
        cap = self._variant_max_mbps
        if not cap:
            self._last_variant_url = None
            return url, None
        lower = url.lower()
        if "m3u8" not in lower and "manifest" not in lower:
            self._last_variant_url = None
            return url, None

        manifest_text = self._fetch_hls_manifest(url, headers=headers)
        if not manifest_text:
            self._last_variant_url = None
            return url, None
        variants = self._parse_hls_variants(manifest_text, url)
        if not variants:
            self._last_variant_url = None
            return url, None

        selected = self._select_hls_variant(variants, cap)
        if not selected:
            self._last_variant_url = None
            return url, None
        self._last_variant_url = selected["url"]
        return selected["url"], selected.get("bandwidth_mbps")

    def _fetch_hls_manifest(self, url: str, headers: Optional[Dict[str, object]] = None) -> Optional[str]:
        """Fetch the HLS manifest without freezing the app.

        The probe is a blocking HTTP GET, so a slow or dead host would hold
        the GUI thread - and the screen reader with it - silent for the whole
        timeout. The fetch runs on a worker thread and the caller waits only
        briefly: a slow host costs the variant selection, not the UI.
        """
        result = {}

        def fetch():
            try:
                result["text"] = self._fetch_hls_manifest_blocking(url, headers)
            except Exception as err:
                LOG.debug("HLS manifest fetch failed: %s", err)
                result["text"] = None

        worker = threading.Thread(target=fetch, name="hls-manifest", daemon=True)
        worker.start()
        worker.join(self._VARIANT_PROBE_WAIT_SECONDS)
        return result.get("text")

    def _fetch_hls_manifest_blocking(self, url: str, headers: Optional[Dict[str, object]] = None) -> Optional[str]:
        req = urllib.request.Request(url, headers=self._request_headers(headers))
        try:
            with urllib.request.urlopen(req, timeout=2) as response:
                data = response.read(512_000)
        except Exception as err:
            LOG.debug("Failed to fetch HLS manifest %s: %s", url, err)
            return None
        try:
            return data.decode("utf-8", errors="ignore")
        except Exception:
            return None

    def _parse_hls_variants(self, manifest_text: str, base_url: str) -> List[dict]:
        variants: List[dict] = []
        if not manifest_text:
            return variants
        lines = manifest_text.splitlines()
        total = len(lines)
        idx = 0
        while idx < total:
            line = lines[idx].strip()
            if line.startswith("#EXT-X-STREAM-INF"):
                attrs = {k: v.strip('"') for k, v in _HLS_ATTR_RE.findall(line)}
                bandwidth_val = attrs.get("AVERAGE-BANDWIDTH") or attrs.get("BANDWIDTH")
                bandwidth_mbps: Optional[float] = None
                if bandwidth_val:
                    try:
                        bandwidth_mbps = max(float(bandwidth_val) / 1_000_000.0, 0.0)
                    except Exception:
                        bandwidth_mbps = None
                uri = ""
                look_ahead = idx + 1
                while look_ahead < total:
                    next_line = lines[look_ahead].strip()
                    if not next_line:
                        look_ahead += 1
                        continue
                    if next_line.startswith("#"):
                        if next_line.startswith("#EXT-X-STREAM-INF"):
                            break
                        look_ahead += 1
                        continue
                    uri = next_line
                    break
                if uri:
                    resolved = urllib.parse.urljoin(base_url, uri)
                    variants.append(
                        {
                            "url": resolved,
                            "bandwidth_mbps": bandwidth_mbps,
                            "raw_bandwidth": bandwidth_val,
                        }
                    )
                idx = look_ahead
                continue
            idx += 1
        return variants

    @staticmethod
    def _select_hls_variant(variants: List[dict], cap_mbps: float) -> Optional[dict]:
        if not variants:
            return None
        eligible = [v for v in variants if v.get("bandwidth_mbps") and v["bandwidth_mbps"] <= cap_mbps]
        if eligible:
            return max(eligible, key=lambda v: v["bandwidth_mbps"] or 0.0)
        with_bandwidth = [v for v in variants if v.get("bandwidth_mbps")]
        if with_bandwidth:
            return min(with_bandwidth, key=lambda v: v["bandwidth_mbps"] or 0.0)
        # No variant reports a usable bandwidth; returning the first entry could
        # exceed the cap, so let the caller fall back to the master playlist.
        return None

    def _ensure_player_window(self) -> None:
        if self._destroyed:
            return
        if self._have_handle:
            return
        if not self.video_panel:
            return
        with self._handle_guard:
            if self._have_handle:
                return
            handle = self.video_panel.GetHandle()
            if not handle:
                if not self._auto_handle_bound:
                    self._auto_handle_bound = True
                    wx.CallLater(int(self._HANDLE_CHECK_INTERVAL * 1000), self._ensure_player_window)
                return
            try:
                if platform.system() == "Windows":
                    self.player.set_hwnd(handle)  # type: ignore[attr-defined]
                elif platform.system() == "Linux":
                    self.player.set_xwindow(handle)  # type: ignore[attr-defined]
                elif platform.system() == "Darwin":
                    self.player.set_nsobject(int(handle))  # type: ignore[attr-defined]
                else:
                    self.player.set_hwnd(handle)  # type: ignore[attr-defined]
                self._have_handle = True
            except Exception as err:
                LOG.warning("Failed to bind video surface: %s", err)
                wx.CallLater(int(self._HANDLE_CHECK_INTERVAL * 1000), self._ensure_player_window)

    @staticmethod
    def _is_likely_audio(url: str) -> bool:
        if not url:
            return False
        lower = url.lower()
        # Common audio extensions
        if lower.endswith((".mp3", ".aac", ".ogg", ".opus", ".flac", ".wav", ".m4a", ".wma")):
            return True
        # Common radio keywords
        if any(token in lower for token in ("radio", "icecast", "shoutcast", "streamon.fm")):
            if ".m3u8" not in lower and ".ts" not in lower:
                return True
        return False

    def _is_current_stream_ts(self, url: str) -> bool:
        """Check if current stream is TS (either by URL extension or detected content-type)."""
        if self._is_linear_ts(url):
            return True
        return self._detected_content_ts

    def _compute_buffer_profile(
        self,
        url: str,
        *,
        bitrate_hint: Optional[float] = None,
        headers: Optional[Dict[str, object]] = None,
    ) -> Tuple[float, dict, Optional[float]]:
        bitrate = bitrate_hint if bitrate_hint and bitrate_hint > 0 else self._estimate_stream_bitrate(url, headers=headers)
        # Honor the requested cache budget, including increases after a stall.
        # Bitrate floors and access-specific padding silently overrode it.
        target = min(self._max_buffer_seconds, max(0.1, self.base_buffer_seconds))
        # A live channel opens on a small cache and plays the rest of the buffer as it comes.
        cache = min(target, QUICK_START_SECONDS) if getattr(self, "_quick_start", False) else target
        cache_ms = int(cache * 1000)
        profile = {
            "network_ms": cache_ms,
            "live_ms": cache_ms,
            "file_ms": cache_ms,
            "disc_ms": cache_ms,
            "adaptive_cache": True,
        }
        return target, profile, bitrate

    def _estimate_stream_bitrate(self, url: str, headers: Optional[Dict[str, object]] = None) -> Optional[float]:
        """Estimate bitrate from URL hints only (no network calls for fast startup)."""
        parsed = urllib.parse.urlparse(url)
        query_hint = self._extract_bitrate_from_query(parsed.query)
        if query_hint:
            return query_hint
        # Skip network probing for fast startup - let buffer tuning use defaults
        return None

    def _detect_stream_content_type(self, url: str, headers: Optional[Dict[str, object]] = None) -> Optional[str]:
        """Detect if the stream is MPEG-TS based on URL patterns.
        
        Returns the content type string if detected, or None.
        Also sets self._detected_content_ts if the content appears to be video/mp2t.
        Uses URL pattern detection (fast, no network call) to avoid startup delay.
        """
        if not url or not url.startswith(("http://", "https://")):
            return None
        
        # Check URL patterns for common IPTV providers that serve TS streams
        lower_url = url.lower()
        parsed = urllib.parse.urlparse(url)
        path_parts = [p for p in (parsed.path or "").split("/") if p]
        
        # Xtream pattern: URLs with numeric channel IDs
        if len(path_parts) >= 2:
            last_part = path_parts[-1].split(".")[0]
            # Check if last part is numeric (channel ID) - common Xtream pattern
            if last_part.isdigit():
                self._detected_content_ts = True
                LOG.debug("Detected likely TS stream via URL pattern: numeric channel ID")
                return "video/mp2t"
            # Also check for /live/ prefix with numeric ID
            if "live" in path_parts and len(path_parts) >= 3:
                for part in path_parts[-2:]:
                    if part.split(".")[0].isdigit():
                        self._detected_content_ts = True
                        LOG.debug("Detected likely TS stream via URL pattern: /live/ with numeric ID")
                        return "video/mp2t"
        
        # Check for common TS URL patterns
        if any(pattern in lower_url for pattern in ("/auth/", "/stream/", "/play/")):
            # These URL patterns often indicate streaming endpoints
            self._detected_content_ts = True
            LOG.debug("Detected likely TS stream via URL pattern: streaming endpoint")
            return "video/mp2t"
        
        return None

    @staticmethod
    def _extract_bitrate_from_query(query: str) -> Optional[float]:
        if not query:
            return None
        pairs = urllib.parse.parse_qsl(query, keep_blank_values=True)
        for key, value in pairs:
            key_l = key.lower()
            if "bitrate" in key_l or "bandwidth" in key_l:
                try:
                    numeric = float(value)
                except Exception:
                    continue
                if numeric > 10_000:
                    return numeric / 1_000_000
                if numeric > 500:
                    return numeric / 1000.0
                if numeric > 0:
                    return numeric
        return None

    def _schedule_restart(self, reason: str, adjust_buffer: bool = False) -> None:
        if self._destroyed or not self._current_url or self._manual_stop or self._gave_up:
            return
        self._pending_xtream_refresh = False
        now = time.monotonic()

        if self._last_restart_ts and (now - self._last_restart_ts) >= self._reconnect_reset_window:
            if self._reconnect_attempts:
                LOG.debug(
                    "Resetting reconnect attempts after %.1fs without retries.",
                    now - self._last_restart_ts,
                )
            self._reconnect_attempts = 0
        if self._pending_restart:
            return
        if now - self._last_restart_ts < self._restart_cooldown:
            return
        never_played_too_long = bool(
            not getattr(self, "_played_since_request", True)
            and getattr(self, "_first_play_request_ts", 0.0)
            and now - self._first_play_request_ts >= self._first_play_deadline_seconds
        )
        if never_played_too_long or self._reconnect_attempts >= self._max_reconnect_attempts:
            if never_played_too_long:
                LOG.info("Giving up: no media %.0fs after the channel was chosen.",
                         now - self._first_play_request_ts)
            if not self._gave_up:
                self._gave_up = True
                self._manual_stop = True
                self._current_url = None
                # The attempt may still be connecting: a server that answers
                # late must not start playing behind "Stream Lost" and hold
                # the provider connection (Codex review on #44).
                self._vlc_generation = getattr(self, "_vlc_generation", 0) + 1
                self._vlc_stop = self._vlc_call(self.player.stop)
                # Build informative error message
                reason_hint = ""
                if self._last_restart_reason:
                    reason_hint = "\n\n" + _("Last error: {reason}").format(reason=self._last_restart_reason)
                wx.CallAfter(
                    self._notify_box,
                    _("Stream disconnected after {count} retries. "
                      "The stream may be offline or experiencing issues.").format(
                        count=self._reconnect_attempts)
                    + reason_hint + "\n\n"
                    + _("Please try another channel or try again later."),
                    _("Stream Lost"),
                    wx.OK | wx.ICON_WARNING,
                )
                self._update_status_label(_("Stream lost"), priority=1)
            return

        self._pending_restart = True
        self._reconnect_attempts += 1
        self._last_restart_ts = now
        self._last_restart_reason = reason
        LOG.info(
            "Attempting stream recovery (%s) [%d/%d]",
            reason,
            self._reconnect_attempts,
            self._max_reconnect_attempts,
        )
        self._update_status_label(_("Reconnecting..."), priority=2)
        # A channel change during the 2-8 s backoff must not be reopened by
        # this retry when it fires (Codex review on #42).
        generation = getattr(self, "_vlc_generation", 0)

        def _do_restart() -> None:
            if generation != getattr(self, "_vlc_generation", 0):
                return  # a newer play() or stop() owns the player now
            self._pending_restart = False
            if self._destroyed or not self._current_url or self._manual_stop or self._gave_up:
                return
            # A Dispatcharr live stream buffers server-side, and its buffer is
            # whatever the saved setting asks for: a bigger client cache only
            # adds delay. Its archive streams are ordinary files and keep the
            # increase.
            if adjust_buffer and not (getattr(self, "_dispatcharr", False)
                                      and self._current_stream_kind == "live"):
                new_base = self.base_buffer_seconds + self._buffer_step_seconds
                new_base = min(new_base, self._max_buffer_seconds)
                if new_base > self.base_buffer_seconds:
                    LOG.info("Increasing base buffer to %.1fs to stabilise playback.", new_base)
                    self.base_buffer_seconds = new_base
                    self._refresh_ts_floor()
                    self._update_cache_bounds()
            try:
                self.play(self._current_url, self._current_title, _retry=True)
            except Exception as err:
                LOG.error("Stream restart failed: %s", err)

        wx.CallLater(self._reconnect_delay_ms(self._reconnect_attempts), _do_restart)

    @staticmethod
    def _reconnect_delay_ms(attempt: int) -> int:
        """Wait before reconnect ``attempt`` (1-based): 0.4, 2, 4, 8, 8, 8 s.

        A blip reconnects at once; a server that is restarting the channel
        gets about 30 s in total instead of four tries in 8 s.
        """
        if attempt <= 1:
            return 400
        return min(1000 * 2 ** (attempt - 1), 8000)

    def _prune_buffer_events(self, now: float) -> None:
        while self._buffering_events and now - self._buffering_events[0] > self._choppy_window_seconds:
            self._buffering_events.popleft()

    def _record_buffer_event(self, now: float) -> None:
        if self._buffer_start_ts is None:
            return
        duration = now - self._buffer_start_ts
        if duration < self._min_buffer_event_seconds:
            return
        self._buffering_events.append(now)
        self._maybe_handle_choppy(now)

    def _maybe_handle_choppy(self, now: float) -> None:
        if not self._has_seen_playing:
            return
        self._prune_buffer_events(now)
        if len(self._buffering_events) < self._choppy_threshold:
            return
        if now - self._last_adjust_ts < self._choppy_cooldown:
            return
        self._last_adjust_ts = now
        self._schedule_restart("detected choppy playback", adjust_buffer=True)

    def _reset_av_watchdog(self) -> None:
        self._av_last_stats = None
        self._av_last_video_progress_ts = None
        self._av_last_audio_progress_ts = None
        self._av_last_network_progress_ts = None
        self._av_video_progress_samples = 0
        self._av_audio_progress_samples = 0

    def _read_av_progress_stats(self) -> Optional[Tuple[int, int, int, int, int]]:
        """Return network/video/audio progress counters from the current media.

        libVLC exposes these counters on ``Media``, not ``MediaPlayer``.  Some
        demuxers do not publish statistics, so callers must retain the older
        presentation-clock watchdog as a fallback.
        """
        try:
            media = self.player.get_media()
            if media is None:
                return None
            stats = vlc.MediaStats()  # type: ignore[attr-defined]
            if not media.get_stats(stats):
                return None
            return (
                int(stats.read_bytes),
                int(stats.decoded_video),
                int(stats.displayed_pictures),
                int(stats.decoded_audio),
                int(stats.played_abuffers),
            )
        except Exception:
            return None

    @staticmethod
    def _counter_group_progressed(current: Tuple[int, ...], previous: Tuple[int, ...]) -> bool:
        # A backwards move means that libVLC reset or wrapped a counter.  Treat
        # that as a fresh baseline instead of reporting a stall.
        return any(now != before for now, before in zip(current, previous))

    def _monitor_av_progress(self, now: float) -> bool:
        """Monitor audio and video within one health model.

        Return True once at least one reliable A/V signal is armed.  The
        caller then suppresses the less precise ``get_time`` test, which may
        stop or continue independently of what the user can actually see and
        hear.
        """
        if self._current_stream_kind != "live":
            self._reset_av_watchdog()
            return False

        current = self._read_av_progress_stats()
        if current is None:
            self._reset_av_watchdog()
            return False

        previous = self._av_last_stats
        self._av_last_stats = current
        network, decoded_video, displayed_video, decoded_audio, played_audio = current

        if previous is None:
            self._av_last_network_progress_ts = now
            self._av_last_video_progress_ts = now
            self._av_last_audio_progress_ts = now
            return False

        prev_network, prev_decoded_video, prev_displayed_video, prev_decoded_audio, prev_played_audio = previous
        if self._counter_group_progressed((network,), (prev_network,)):
            self._av_last_network_progress_ts = now

        video_progressed = self._counter_group_progressed(
            (decoded_video, displayed_video),
            (prev_decoded_video, prev_displayed_video),
        )
        audio_progressed = self._counter_group_progressed(
            (decoded_audio, played_audio),
            (prev_decoded_audio, prev_played_audio),
        )

        # Video output is deliberately disabled when the player runs hidden.
        # Requiring repeated progress before arming also avoids treating a
        # radio station's one-off album-art frame as live television.
        video_was_armed = self._av_video_progress_samples >= self._av_min_progress_samples
        audio_was_armed = self._av_audio_progress_samples >= self._av_min_progress_samples
        if self._video_visible and video_progressed:
            self._av_video_progress_samples += 1
            self._av_last_video_progress_ts = now
        if audio_progressed:
            self._av_audio_progress_samples += 1
            self._av_last_audio_progress_ts = now

        video_armed = bool(
            self._video_visible
            and not self._audio_only
            and self._av_video_progress_samples >= self._av_min_progress_samples
        )
        audio_armed = self._av_audio_progress_samples >= self._av_min_progress_samples
        armed = video_armed or audio_armed
        if (video_armed and not video_was_armed) or (audio_armed and not audio_was_armed):
            LOG.debug(
                "Playback health watchdog armed: video=%s, audio=%s",
                video_armed,
                audio_armed,
            )

        since_start = now - self._play_start_monotonic if self._play_start_monotonic else float("inf")
        if not armed or since_start < self._av_startup_grace_seconds + self.base_buffer_seconds:
            return armed

        video_stalled = bool(
            video_armed
            and self._av_last_video_progress_ts is not None
            and now - self._av_last_video_progress_ts >= self._av_stall_threshold_seconds
        )
        audio_stalled = bool(
            audio_armed
            and self._av_last_audio_progress_ts is not None
            and now - self._av_last_audio_progress_ts >= self._av_stall_threshold_seconds
        )
        if not video_stalled and not audio_stalled:
            return True

        LOG.info(
            "Playback health watchdog detected stalled media: video=%s, audio=%s, "
            "network_recent=%s",
            video_stalled,
            audio_stalled,
            bool(
                self._av_last_network_progress_ts is not None
                and now - self._av_last_network_progress_ts < self._av_stall_threshold_seconds
            ),
        )
        self._reset_av_watchdog()
        self._stall_ticks = 0
        self._last_position_ms = None
        self._schedule_restart("playback stalled", adjust_buffer=True)
        return True

    def _monitor_playback_progress(self, now: float, state_key: str) -> None:
        if not self._has_seen_playing or state_key != "playing":
            if state_key != "playing":
                self._stall_ticks = 0
                self._last_position_ms = None
                self._reset_av_watchdog()
            return

        if self._monitor_av_progress(now):
            # Reliable media counters supersede the presentation clock.  Keep
            # its baseline current so a temporary loss of stats does not look
            # like an immediate position stall.
            try:
                self._last_position_ms = self.player.get_time()
            except Exception:
                self._last_position_ms = None
            self._stall_ticks = 0
            return
        # libVLC reports Playing while it is still filling its cache, and the
        # clock does not move until the cache is full.  Without this grace a
        # restart that raised the buffer to 12 s was itself judged stalled 4 s
        # later, and each retry raised the buffer again: Sky Witness
        # reconnected four times in 15 s.
        since_start = now - self._play_start_monotonic if self._play_start_monotonic else float("inf")
        if since_start < self._av_startup_grace_seconds + self.base_buffer_seconds:
            self._stall_ticks = 0
            self._last_position_ms = None
            return
        try:
            position = self.player.get_time()
        except Exception:
            position = None
        if position is None or position < 0:
            self._stall_ticks = 0
            self._last_position_ms = None
            return
        if self._last_position_ms is None:
            self._last_position_ms = position
            self._stall_ticks = 0
            return
        # Check for position going backwards (timestamp discontinuity in live TS streams)
        # This is normal for live streams - don't count as a stall
        if position < self._last_position_ms - 1000:
            # Significant backwards jump (>1s) - likely timestamp reset, reset tracking
            self._last_position_ms = position
            self._stall_ticks = 0
            return
        if position <= self._last_position_ms + 200:
            self._stall_ticks += 1
        else:
            self._stall_ticks = 0
        self._last_position_ms = position
        # The status timer runs every 500 ms; match the A/V watchdog's patience.
        if self._stall_ticks * 0.5 >= self._av_stall_threshold_seconds:
            self._stall_ticks = 0
            self._schedule_restart("playback stalled", adjust_buffer=True)

    def _should_auto_recover_on_end(self) -> bool:
        # The retry budget is _schedule_restart's to enforce: it tells the
        # user the stream was lost. Checking it here ended the last retry
        # silently on "Ended" with no message.
        if self._manual_stop or not self._current_url:
            return False
        try:
            length = self.player.get_length()
        except Exception:
            length = -1
        if length <= 0:
            return True
        try:
            current = self.player.get_time()
        except Exception:
            current = -1
        if current < 0:
            return True
        return (length - current) > self._end_near_threshold_ms

    @staticmethod
    def _focused_window():
        """The window that has the keyboard focus, or None.

        wx raises when there is no application object at all, and the focus
        is nothing there anyway.
        """
        try:
            return wx.Window.FindFocus()
        except Exception:
            return None

    def _focus_control_step(self, forward: bool) -> None:
        order = [ctrl for ctrl in self._controls_focus_order
                 if ctrl and ctrl.IsShown() and ctrl.IsEnabled()]
        if not order:
            return
        current = wx.Window.FindFocus()
        try:
            idx = order.index(current)
        except ValueError:
            idx = 0 if forward else len(order) - 1
        else:
            idx = (idx + 1) % len(order) if forward else (idx - 1) % len(order)
        target = order[idx]
        if target:
            target.SetFocus()

    def _on_toggle_pause(self, _event: Optional[wx.Event] = None) -> None:
        resume = getattr(self, '_on_buffer_resume', None)
        if getattr(self, '_is_paused', False) and callable(resume) and resume():
            return
        if self._gave_up:
            return
        switch = getattr(self, "_vlc_switch", None)
        if switch is not None and not switch.done() and not self._manual_stop:
            # libVLC still reports the old stream's state; act on what the
            # user asked for and let it land after the new stream starts.
            self._is_paused = not self._is_paused
            if getattr(self, "_subtitle_sink", None) is not None:
                self._subtitle_sink.set_paused(self._is_paused)
            self._vlc_call(lambda paused=int(self._is_paused): self.player.set_pause(paused))
            self.play_pause_btn.SetLabel(_("Resume") if self._is_paused else _("Pause"))
            self.play_pause_btn.SetName(self.play_pause_btn.GetLabel())
            return
        state = None
        try:
            state = self.player.get_state()
        except Exception:
            state = None

        can_resume = bool(self._current_url or self._last_resolved_url)
        is_stopped_state = False
        try:
            is_stopped_state = bool(state in (vlc.State.Stopped, vlc.State.Ended))  # type: ignore[attr-defined]
        except Exception:
            # If vlc.State is unavailable, fall back to simple string check
            is_stopped_state = str(state).lower() in {"state.stopped", "stopped", "ended"}

        if self._manual_stop and can_resume:
            # Manual stop: treat the button as Play to resume the last media.
            self._manual_stop = False
            self._gave_up = False
            self._pending_restart = False
            self._reconnect_attempts = 0
            self._status_timer.Start(500)
            try:
                if self._current_url:
                    # Reopen what the window shows: a Stop pressed mid-switch
                    # left the player holding the previous channel, or none.
                    self.play(self._current_url, self._current_title, _retry=True)
                else:
                    self._vlc_call(self.player.play)
                self._is_paused = False
                self.play_pause_btn.SetLabel(_("Pause"))
                self.play_pause_btn.SetName(self.play_pause_btn.GetLabel())
                self._update_status_label(_("Buffering..."))
            except Exception:
                LOG.debug("InternalPlayerFrame._on_toggle_pause: ignored exception", exc_info=True)
            return

        if is_stopped_state and can_resume:
            # VLC reports stopped but not from a manual stop; try to restart.
            try:
                self._vlc_call(self.player.play)
                self._is_paused = False
                self.play_pause_btn.SetLabel(_("Pause"))
                self.play_pause_btn.SetName(self.play_pause_btn.GetLabel())
                self._status_timer.Start(500)
                self._update_status_label(_("Buffering..."))
            except Exception:
                LOG.debug("InternalPlayerFrame._on_toggle_pause: ignored exception", exc_info=True)
            return

        try:
            self._vlc_call(self.player.pause)
            self._is_paused = not self._is_paused
            if getattr(self, "_subtitle_sink", None) is not None:
                self._subtitle_sink.set_paused(self._is_paused)
            self.play_pause_btn.SetLabel(_("Resume") if self._is_paused else _("Pause"))
            self.play_pause_btn.SetName(self.play_pause_btn.GetLabel())
        except Exception:
            LOG.debug("InternalPlayerFrame._on_toggle_pause: ignored exception", exc_info=True)

    def _on_record(self, _event: Optional[wx.Event] = None) -> None:
        """Start (or stop) recording the channel that is playing right now."""
        if not self._on_record_cb:
            message_box(_("Recording is not available from this window."),
                          _("Record"), wx.OK | wx.ICON_INFORMATION)
            return
        try:
            self._on_record_cb()
        except Exception as exc:
            LOG.error("Record callback failed: %s", exc)

    def set_recording_state(self, active: bool) -> None:
        """Reflect the recorder's state on the button and the menu item.

        The button is a toggle, so its label has to say what pressing it does
        now; a screen reader reads the same text, so the accessible name is
        updated with it.
        """
        active = bool(active)
        self._is_recording = active
        label = _("Stop Recording") if active else _("Record")
        try:
            self.record_btn.SetLabel(label)
            self.record_btn.SetName(label)
            item = getattr(self, "record_menu_item", None)
            if item is not None:
                item.SetItemLabel(self._shortcut_label(label, "record"))
            self.controls_panel.Layout()
        except Exception:
            LOG.debug("InternalPlayerFrame.set_recording_state: ignored exception", exc_info=True)

    def _on_cast(self, _event: Optional[wx.Event] = None) -> None:
        if not self._on_cast_cb:
            message_box(_("Casting is unavailable because the caster is not initialised."), _("Casting"), wx.OK | wx.ICON_INFORMATION)
            return
        url = self._current_url or self._last_resolved_url or ""
        if not url:
            message_box(_("No active stream to cast."), _("Casting"), wx.OK | wx.ICON_WARNING)
            return
        try:
            self._on_cast_cb(url, self._current_title or "IPTV Stream", self._current_headers)
        except Exception as exc:
            LOG.error("Cast callback failed: %s", type(exc).__name__)
            def restore_focus():
                # The player can be closed while the box waits behind another
                # one, and a destroyed window raises on every call.
                if self._destroyed:
                    return
                try:
                    if not self.IsShown():
                        return
                    self.Raise()
                    self.cast_btn.SetFocus()
                except RuntimeError:
                    LOG.debug("Cast focus restore skipped: the player is gone", exc_info=True)

            self._notify_box(_("Casting Error"), _("Casting"), wx.OK | wx.ICON_ERROR,
                             parent=self, on_dismiss=restore_focus)

    @staticmethod
    def _localized_state(state_name: str) -> str:
        """Translate a libVLC state name for the status label, with a graceful fallback."""
        labels = {
            "Nothingspecial": _("Idle"),
            "Opening": _("Opening"),
            "Buffering": _("Buffering..."),
            "Playing": _("Playing"),
            "Paused": _("Paused"),
            "Stopped": _("Stopped"),
            "Ended": _("Ended"),
            "Error": _("Error"),
        }
        return labels.get(state_name.capitalize(), state_name.capitalize())

    def _update_playback_controls(self) -> None:
        can_play = bool(self._current_url or self._last_resolved_url) and not self._gave_up
        can_stop = bool(self._current_url) and not self._manual_stop and not self._gave_up
        focused = wx.Window.FindFocus()
        self.play_pause_btn.Enable(can_play)
        self.stop_btn.Enable(can_stop)
        self.play_pause_menu_item.Enable(can_play)
        self.stop_menu_item.Enable(can_stop)
        if not can_stop:
            self.play_pause_btn.SetLabel(_("Play"))
        self.play_pause_btn.SetName(self.play_pause_btn.GetLabel())
        # MSW can keep focus on a disabled button; wxGTK can drop it entirely.
        # Keep a focus target that the toolkit has already moved elsewhere.
        if focused in (self.play_pause_btn, self.stop_btn) and not focused.IsEnabled():
            current = wx.Window.FindFocus()
            if current is None or current is focused:
                self._focus_control_step(True)

    def _update_status_label(self, prefix: str = "", volume_override: Optional[int] = None,
                             *, priority: int = 3) -> None:
        self._update_playback_controls()
        bitrate_txt = ""
        if self._last_bitrate_mbps:
            bitrate_txt = " | " + _("~{value} Mbps").format(value=f"{self._last_bitrate_mbps:.1f}")
        buf_txt = _("{value}s buffer").format(value=f"{self._last_buffer_seconds:.1f}")

        vol = int(self._volume_value) if volume_override is None else volume_override
        vol_txt = " | " + _("Vol {value}%").format(value=vol)
        if getattr(self, "_muted", False):
            vol_txt += " | " + _("Muted")
        
        real_prefix = prefix if prefix else self._last_status_prefix
        if prefix:
            self._last_status_prefix = prefix

        audio_txt = ""
        if getattr(self, "_audio_track_label", ""):
            audio_txt = " | " + _("Audio: {name}").format(name=self._audio_track_label)

        label = f"{real_prefix}{(' ' if real_prefix else '')}{buf_txt}{bitrate_txt}{vol_txt}{audio_txt}"
        label = label.strip()
        if self.status_label.GetLabel() == label:
            return
        self.status_label.SetLabel(label)
        if prefix and getattr(self, "announcement_level", 2) >= priority:
            self._speak(self.status_label)

    def _notify_box(self, message: str, caption: str, style: int,
                    *, parent=None, on_dismiss=None) -> None:
        """Show a box the timer raised, through the app's modal queue.

        A bare wx.MessageBox opened while another box is up nests a second
        message loop, which can leave the main window disabled for good.
        """
        if self._destroyed:
            return
        try:
            owner = self.GetParent()
        except RuntimeError:
            # The player (or the main window it belongs to) is already gone.
            owner = None
        show = getattr(owner, "_show_or_queue_message_box", None)
        if show is not None:
            if parent is None and on_dismiss is None:
                show(message, caption, style)
            else:
                show(message, caption, style, parent=parent, on_dismiss=on_dismiss)
        else:
            try:
                message_box(message, caption, style, parent=parent)
            finally:
                if on_dismiss is not None:
                    on_dismiss()

    def _speak(self, ctrl: wx.Window, category: str = "playback") -> None:
        """Read ``ctrl`` aloud; through the main window when this one is not in front."""
        if not self.announce_events.get(category, True):
            return
        try:
            active = self.IsActive()
            owner = self.GetParent()
        except RuntimeError:
            return
        if active:
            live_announce.notify(ctrl)
            return
        speak = getattr(owner, "_speak", None)
        if speak is not None:
            speak(ctrl.GetLabel(), category)

    @staticmethod
    def _state_name(state) -> str:
        """libVLC's state as a bare word: "Playing", "Buffering", "Error"...

        python-vlc's State enum is a ctypes int, not a stdlib enum, and on
        3.0.21203 it has no ``.name`` at all - ``str(state)`` gives
        "State.Playing". Lower-casing that yields "state.playing", which never
        equalled "playing", so every state-driven behaviour in the timer went
        silently dead: the remembered audio track was never applied, stall and
        buffering recovery never ran, and the status label read out the raw
        "State.playing". Take the part after the dot so both shapes work.
        """
        if state is None:
            return "Unknown"
        name = getattr(state, "name", None)
        if not isinstance(name, str) or not name:
            name = str(state)
        return name.rsplit(".", 1)[-1].strip() or "Unknown"

    def _apply_recording_seek(self, request):
        generation, position, deadline = request
        if generation != self._vlc_generation or self._manual_stop:
            self._recording_seek_when_ready = None
            return
        length = self.player.get_length() if self.player.is_seekable() else 0
        if length > 0:
            self._recording_seek_when_ready = None
            self._seek_media(target=min(position, length - 1))
        elif time.monotonic() >= deadline:
            self._recording_seek_when_ready = None
            self._navigation_message(_("The player could not seek to the requested position."))

    def _fail_queued_recording(self, queue, generation, ticket, reason):
        if generation != self._vlc_generation or queue.ticket is not ticket or self._destroyed:
            return
        queue.stop()
        self.stop(manual=True)
        self._navigation_message(_("Playback queue stopped at {title}. {reason}").format(
            title=(getattr(self, "_episode_channel", {}) or {}).get("name", ""), reason=reason))

    def _on_timer(self, _event: wx.TimerEvent) -> None:
        opening_seek = getattr(self, "_recording_seek_when_ready", None)
        if opening_seek:
            self._apply_recording_seek(opening_seek)
        poll_seek = getattr(self, '_poll_media_seek', None)
        if callable(poll_seek) and poll_seek():
            return
        poll = getattr(self, '_on_buffer_poll', None)
        if callable(poll) and poll():
            return
        switch = getattr(self, "_vlc_switch", None)
        if switch is not None and not switch.done():
            return  # the old stream's Stopped state is not a dropout
        self._refresh_audio_track_choice()
        try:
            state = self.player.get_state()
        except Exception:
            state = None
        state_name = self._state_name(state)
        state_key = state_name.lower()
        now = time.monotonic()
        if getattr(self, "_resume_config", None) is not None:
            self._save_resume_checkpoint()

        first_playing = False
        if self._last_state_name != state_key:
            self._last_state_name = state_key
            if state_key == "playing":
                first_playing = not getattr(self, "_played_since_request", False)
                self._has_seen_playing = True
                self._played_since_request = True
                self._stall_ticks = 0
                self._xtream_refresh_count = 0
            elif state_key != "playing":
                self._stall_ticks = 0

        if state_key == "playing":
            queue = getattr(self, "_recording_queue", None)
            ticket = getattr(self, "_recording_queue_ticket", None)
            if ticket is not None and queue is not None and queue.ticket is ticket:
                started = getattr(queue, "started", None)
                if callable(started):
                    started(self, self._vlc_generation, ticket)
            if getattr(self, '_subtitle_timing_pending', False):
                self._subtitle_timing_pending = False
                delay = getattr(self, '_subtitle_timing_ms', 0)
                # libVLC resets delay at set_media and rejects setting it
                # before input starts. Restore a reconnect's adjustment only
                # once Playing exists; new media already has its native zero.
                if delay:
                    try:
                        if self.player.video_set_spu_delay(delay * 1000) < 0:
                            raise ValueError('libVLC rejected subtitle delay')
                    except Exception:
                        LOG.warning('Could not restore subtitle timing', exc_info=True)
                if getattr(self, '_audio_delay_ms', 0):
                    self.player.audio_set_delay(self._audio_delay_ms * 1000)
            self._maybe_apply_preferred_audio_track()
            self._maybe_reapply_audio_track()

        self._monitor_playback_progress(now, state_key)
        if state_key == "buffering":
            if self._buffer_start_ts is None:
                self._buffer_start_ts = now
            buffer_duration = now - self._buffer_start_ts
            # A pause is not an ended TS segment: keep the connection, then
            # use backed-off recovery with a larger cache if it stays stalled.
            if self._has_seen_playing and not self._pending_restart and buffer_duration >= 10.0:
                self._schedule_restart("prolonged buffering", adjust_buffer=True)
        else:
            if self._buffer_start_ts is not None:
                self._record_buffer_event(now)
            self._buffer_start_ts = None

        if (
            not self._has_seen_playing
            and state_key in ("nothingspecial", "opening", "buffering")
            and self._play_start_monotonic
            and not self._pending_restart
            and now - self._play_start_monotonic >= self._first_start_buffer_timeout_seconds
        ):
            # Opening counts too: a silent server never gets libVLC to
            # Buffering. Nothing arrived, so a bigger buffer would not help.
            self._schedule_restart("no media received")

        prefix = _("Paused") if self._is_paused else self._localized_state(state_name)

        if state_key == "error":
            queue = getattr(self, "_recording_queue", None)
            ticket = getattr(self, "_recording_queue_ticket", None)
            if ticket is not None and queue is not None and queue.ticket is ticket:
                InternalPlayerFrame._fail_queued_recording(self, queue, self._vlc_generation, ticket, _("Playback Error"))
                return
            if not self._restart_expected_xtream_live():
                self._schedule_restart("playback error", adjust_buffer=True)
                prefix = _("Reconnecting...")
            else:
                prefix = _("Refreshing stream...")
        elif state_key == "stopped":
            if not self._manual_stop:
                if not self._restart_expected_xtream_live():
                    self._schedule_restart("stream stopped unexpectedly")
                    prefix = _("Reconnecting...")
                else:
                    prefix = _("Refreshing stream...")
        elif state_key == "ended":
            queue = getattr(self, "_recording_queue", None)
            ticket = getattr(self, "_recording_queue_ticket", None)
            queued_end = (ticket is not None and queue is not None and queue.ticket is ticket
                          and not self._manual_stop and self._current_stream_kind == "vod")
            if queued_end:
                # Ended is a local file's EOF. libVLC may already have reset
                # the media clock, which is only a reconnect hint for streams.
                self.stop(manual=False)
                prefix = _("Ended")
                wx.CallAfter(queue.ended, self, self._vlc_generation, ticket)
            elif self._restart_expected_xtream_live():
                prefix = _("Refreshing stream...")
            elif self._should_auto_recover_on_end():
                self._schedule_restart("stream ended unexpectedly")
                prefix = _("Reconnecting...")
            else:
                import episode_continuation
                continue_episode = episode_continuation.natural_end(
                    getattr(self, "_current_stream_kind", ""), self._has_seen_playing,
                    self._manual_stop, self.player.get_time(), self.player.get_length())
                self.stop(manual=False)
                prefix = _("Ended")
                if continue_episode:
                    import episode_continuation_ui
                    wx.CallAfter(episode_continuation_ui.finished, self, self._vlc_generation)
        elif state_key == "buffering":
            prefix = _("Buffering...")

        if self._pending_restart:
            prefix = _("Refreshing stream...") if self._pending_xtream_refresh else _("Reconnecting...")
        elif self._gave_up:
            prefix = _("Stream lost")

        if (first_playing and platform.system() == "Darwin"
                and not (self._pending_restart or self._gave_up or self._is_paused
                         or getattr(self, "_manual_stop", False))):
            # Confirm successful playback at the default announcement level.
            # Subsequent buffered updates and recoveries stay detailed status.
            self._update_status_label(prefix, priority=2)
        else:
            self._update_status_label(prefix)

    def _on_video_panel_resize(self, event: wx.Event) -> None:
        self._ensure_player_window()
        event.Skip()

    def _on_video_panel_destroy(self, _event: wx.Event) -> None:
        self._have_handle = False

    def _on_video_panel_click(self, _event: wx.Event) -> None:
        self._focus_control_step(True)

    def _on_navigation_key(self, event: wx.NavigationKeyEvent) -> None:
        self._focus_control_step(event.GetDirection())
        event.Skip(False)

    def _on_mouse_wheel(self, event: wx.MouseEvent) -> None:
        rot = event.GetWheelRotation()
        if rot > 0:
            self._adjust_volume(2)
        elif rot < 0:
            self._adjust_volume(-2)

    def _on_key_down(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        if key == wx.WXK_TAB and not event.ControlDown() and not event.AltDown():
            self._focus_control_step(not event.ShiftDown())
            return
        if (wx.Window.FindFocus() is getattr(self, "audio_track_choice", None)
                and key in (wx.WXK_UP, wx.WXK_NUMPAD_UP, wx.WXK_DOWN, wx.WXK_NUMPAD_DOWN)):
            event.Skip()
            return
        key = {wx.WXK_NUMPAD_UP: wx.WXK_UP,
               wx.WXK_NUMPAD_DOWN: wx.WXK_DOWN}.get(key, key)
        flags = (wx.ACCEL_CTRL if event.ControlDown() else 0)
        flags |= wx.ACCEL_SHIFT if event.ShiftDown() else 0
        flags |= wx.ACCEL_ALT if event.AltDown() else 0
        action = next((name for name, value in self._shortcuts.items()
                       if shortcuts.parse(value)[:2] == (flags, key)), None)
        if action is None and flags == wx.ACCEL_CTRL and key in (wx.WXK_UP, wx.WXK_DOWN):
            # Preserve the original fast-volume variant when arrows remain the
            # configured volume keys.
            name = "volume_up" if key == wx.WXK_UP else "volume_down"
            if self._shortcuts[name] in {"Up", "Down"}:
                action = name
        if action in SEEK_ACTIONS:
            self._seek_media(delta=SEEK_ACTIONS[action][0])
        elif action == "go_to_time":
            self._go_to_media_time()
        elif action == "media_time":
            self._announce_media_time()
        elif action == 'previous_episode':
            self._navigate_episode(-1)
        elif action == 'next_episode':
            self._navigate_episode(1)
        elif action == 'subtitle_timing':
            self._subtitle_timing()
        elif action == "next_in_list":
            self.GetParent()._step_channel(1)
        elif action == "previous_in_list":
            self.GetParent()._step_channel(-1)
        elif action == "stream_details":
            self._show_stream_details()
        elif action == "volume_up":
            self._adjust_volume(5 if event.ControlDown() else 2)
        elif action == "volume_down":
            self._adjust_volume(-5 if event.ControlDown() else -2)
        elif action == "mute":
            self.toggle_mute()
        elif action == "audio_track":
            self._cycle_audio_track()
        elif action == "subtitles":
            self._cycle_subtitle()
        elif action == "speak_subtitles":
            self._toggle_speak_subtitles()
        elif action == "read_subtitle":
            self._read_current_subtitle()
        elif action == "previous_subtitle":
            self._review_subtitle(-1)
        elif action == "next_subtitle":
            self._review_subtitle(1)
        elif action == "fullscreen":
            self._set_fullscreen(not self._fullscreen)
        elif action == "play_pause":
            self._on_toggle_pause()
        elif action == "stop":
            self.stop(manual=True)
        elif action == "record":
            self._on_record(None)
        elif action == "cast":
            self._on_cast()
        elif action == "hide":
            self._hide_player()
        elif action == "exit":
            self._exit_player()
        elif action == "what_is_playing":
            self.GetParent()._announce_what_is_playing()
        elif key == wx.WXK_ESCAPE and self._fullscreen:
            self._set_fullscreen(False)
        else:
            event.Skip()
            return
        return

    def _schedule_volume_apply(self) -> None:
        generation = getattr(self, "_vlc_generation", 0)
        def _apply() -> None:
            if self._destroyed or generation != getattr(self, "_vlc_generation", 0):
                return
            try:
                # The requested volume/mute belongs to the user, not the new
                # VLC input, which may report a default or faded value here.
                self.player.audio_set_volume(round(self._volume_value * getattr(self, "_sleep_gain", 1.0)))
                self.player.audio_set_mute(getattr(self, "_muted", False))
                if getattr(self, "_sleep_gain", 1.0) == 1.0:
                    self._sleep_volume_dirty = False
                self._sync_volume_slider()
            except Exception:
                LOG.debug("InternalPlayerFrame._schedule_volume_apply._apply: ignored exception", exc_info=True)

        wx.CallLater(150, _apply)

    def _sync_volume_slider(self) -> None:
        if hasattr(self, "volume_slider") and self.volume_slider:
            try:
                self.volume_slider.SetValue(int(min(200, max(0, self._volume_value))))
            except Exception:
                LOG.debug("InternalPlayerFrame._sync_volume_slider: ignored exception", exc_info=True)

    def _on_volume_slider(self, event: wx.CommandEvent) -> None:
        try:
            value = int(self.volume_slider.GetValue())
        except Exception:
            return
        self._apply_volume(value)
        event.Skip(False)

    def _adjust_volume(self, delta: int) -> None:
        new_val = max(0, min(200, self._volume_value + delta))
        if new_val != self._volume_value:
            self._apply_volume(new_val)

    def _apply_volume(self, value: float, *, remember=True) -> None:
        value = max(0, min(200, int(value)))
        self._volume_value = value
        ival = int(value)
        
        # 1. Update UI immediately
        self._update_status_label()
        if self.volume_slider.GetValue() != ival:
            self.volume_slider.SetValue(ival)
            
        # 2. Apply to VLC immediately
        # A volume adjustment does not accidentally undo an explicit mute.
        try:
            self.player.audio_set_volume(round(ival * getattr(self, "_sleep_gain", 1.0)))
            self.player.audio_set_mute(getattr(self, "_muted", False))
        except Exception:
            LOG.debug("InternalPlayerFrame._apply_volume: ignored exception", exc_info=True)
        if remember and getattr(self, "_volume_context", "") and callable(getattr(self, "_volume_remember", None)):
            pending = getattr(self, "_volume_write", None)
            if pending is not None:
                pending.Stop()
            self._volume_pending = (self._volume_context, value, self._volume_remember)
            self._volume_write = wx.CallLater(400, self._flush_channel_volume)

    def _flush_channel_volume(self):
        pending = getattr(self, "_volume_write", None)
        if pending is not None:
            pending.Stop()
        self._volume_write = None
        proposal = getattr(self, "_volume_pending", None)
        self._volume_pending = None
        if proposal:
            key, value, save = proposal
            try:
                save(key, value)
            except Exception as error:
                if not getattr(self, "_destroyed", False):
                    self._notify_box(_("The channel volume could not be saved:\n{error}").format(error=error),
                                     _("Volume"), wx.OK | wx.ICON_ERROR)

    def set_volume_context(self, key, value, remember):
        self._flush_channel_volume()
        self._volume_context = key
        self._volume_remember = remember
        self._apply_volume(value, remember=False)

    def toggle_mute(self, _event=None):
        muted = not getattr(self, "_muted", False)
        try:
            self.player.audio_set_mute(muted)
        except Exception:
            self._update_status_label(_("The player could not change its mute state."), priority=1)
            return
        self._muted = muted
        self.mute_item.Check(muted)
        self._update_status_label(_("Muted") if muted else _("Sound restored"), priority=1)

    # -------------------------------------------------------------- audio track
    @staticmethod
    def _decode_track_name(raw) -> str:
        """Turn a libVLC track description entry into a str.

        libVLC hands back ``bytes`` for non-ASCII track names (Polish names,
        German "Hoerfilm"), and letting ``str()`` render that produces the
        bytes repr (``b'...'``) - a name that can never match a saved
        preference, cannot be shown in the track menu, and (stored as bytes in
        the JSON config) breaks ``json.dump`` so the whole preference write
        silently fails. Decode defensively; a mojibake fallback is still better
        than a bytes repr.
        """
        if raw is None:
            return ""
        if isinstance(raw, bytes):
            try:
                return raw.decode("utf-8").strip()
            except UnicodeDecodeError:
                try:
                    return raw.decode("utf-8", "replace").strip()
                except Exception:
                    return ""
        return str(raw).strip()


    @staticmethod
    def _normalise_audio_tracks(description) -> List[Tuple[int, str]]:
        """Turn a libVLC track description into filtered (id, name) pairs."""
        tracks: List[Tuple[int, str]] = []
        if not description:
            return tracks
        for entry in description:
            try:
                tid = int(entry[0])
            except (TypeError, ValueError, IndexError):
                continue
            if tid < 0:
                continue
            name = ""
            try:
                if len(entry) > 1 and entry[1]:
                    name = InternalPlayerFrame._decode_track_name(entry[1])
            except Exception:
                name = ""
            if not name:
                name = _("Track {id}").format(id=tid)
            tracks.append((tid, name))
        return tracks

    @staticmethod
    def _next_audio_track_id(tracks: List[Tuple[int, str]], current_id: Optional[int]) -> Optional[int]:
        if not tracks:
            return None
        ids = [t[0] for t in tracks]
        if current_id in ids:
            idx = ids.index(current_id)
            return ids[(idx + 1) % len(ids)]
        return ids[0]

    def _get_audio_tracks(self) -> List[Tuple[int, str]]:
        try:
            description = self.player.audio_get_track_description()
        except Exception:
            return []
        return self._normalise_audio_tracks(description)

    def _refresh_audio_track_choice(self) -> None:
        """Expose the current libVLC audio track as a keyboard-reachable control."""
        choice = getattr(self, "audio_track_choice", None)
        if choice is None:
            return
        tracks = self._get_audio_tracks()
        signature = tuple(tracks)
        current = self._current_audio_track_id()
        if signature != self._audio_track_choice_signature:
            self._audio_track_choice_signature = signature
            self._audio_track_choice_ids = [track_id for track_id, _name in tracks]
            choice.SetItems([name for _track_id, name in tracks])
            # Disabling the focused control leaves the player with no focus
            # at all (or with the focus on an unusable control), and the
            # tracks come back a moment later. Through the class: test
            # doubles stand in for the frame here.
            focused = InternalPlayerFrame._focused_window()
            choice.Enable(bool(tracks))
            if focused is choice and not choice.IsEnabled():
                now = InternalPlayerFrame._focused_window()
                if now is None or now is choice:
                    self._focus_control_step(True)
        if not tracks:
            choice.SetName(_("No audio tracks available"))
            return
        selected = active_audio_track_index(
            tracks, current, getattr(self, "_wanted_audio_track_name", ""))
        choice.SetSelection(selected)
        choice.SetName(_("Audio Track: {name}").format(name=tracks[selected][1]))

    def _on_audio_track_choice(self, _event: wx.CommandEvent) -> None:
        try:
            index = self.audio_track_choice.GetSelection()
            track_id = self._audio_track_choice_ids[index]
        except (AttributeError, IndexError):
            return
        self._select_audio_track(track_id, manual=True)
        self._refresh_audio_track_choice()

    def _current_audio_track_id(self) -> Optional[int]:
        try:
            return self.player.audio_get_track()
        except Exception:
            return None

    def _select_audio_track(self, track_id: int, manual: bool = False) -> None:
        name = ""
        track_index = 0
        tracks = self._get_audio_tracks()
        for index, (tid, tname) in enumerate(tracks):
            if tid == track_id:
                name = tname
                track_index = index
                break
        if tracks:
            # Remember the position as well as the name: a provider that
            # renumbers or renames its tracks between connections still has
            # the same audio in the same slot, and a name-only memory used to
            # miss it and leave the stream on its first track.
            self._audio_track_fallback_index = track_index
        try:
            self.player.audio_set_track(track_id)
        except Exception:
            LOG.debug("InternalPlayerFrame._select_audio_track: ignored exception", exc_info=True)
            self._update_status_label(_("Audio track unavailable"), priority=1)
            return
        if not name:
            name = _("Track {id}").format(id=track_id)
        self._wanted_audio_track_name = name
        self._audio_track_label = name
        # A deliberate pick from the menu, the choice control or the cycle
        # hotkey carries to every later stream, not just this one. An
        # automatic preferred-track match does not: it is already covered by
        # its keyword.
        if manual:
            self._last_manual_audio_track = name
            self._channel_audio_track = name
            if self._on_last_track_changed_cb:
                try:
                    self._on_last_track_changed_cb(name, track_index)
                except Exception:
                    LOG.debug("InternalPlayerFrame._select_audio_track: ignored exception", exc_info=True)
        self._audio_reapply_pending = False
        self._update_status_label(_("Audio: {name}").format(name=name), priority=2)
        self._refresh_audio_track_choice()

    def _cycle_audio_track(self) -> None:
        tracks = self._get_audio_tracks()
        if not tracks:
            self._update_status_label(_("No audio tracks available"))
            return
        if len(tracks) < 2:
            self._update_status_label(_("Audio: {name}").format(name=tracks[0][1]))
            return
        active = active_audio_track_index(
            tracks, self._current_audio_track_id(),
            getattr(self, "_wanted_audio_track_name", ""))
        nxt = self._next_audio_track_id(tracks, tracks[active][0])
        if nxt is not None:
            self._select_audio_track(nxt, manual=True)

    def _on_any_menu_open(self, event: wx.MenuEvent) -> None:
        try:
            menu = event.GetMenu()
        except Exception:
            menu = None
        if menu is self.audio_track_menu:
            self._on_audio_track_menu_open(event)
        elif menu is self.subtitle_menu:
            self._on_subtitle_menu_open()
        event.Skip()

    def _subtitle_tracks(self) -> List[Tuple[int, str]]:
        try:
            tracks = self.player.video_get_spu_description() or []
        except Exception:
            return []
        result = []
        for track_id, raw_name in tracks:
            name = self._decode_track_name(raw_name)
            result.append((int(track_id), name or _("Track {id}").format(id=track_id)))
        return result

    def _select_subtitle(self, track_id: int) -> None:
        try:
            if self.player.video_set_spu(track_id) == -1:
                raise RuntimeError(_("Subtitle track unavailable"))
        except Exception as err:
            self._update_status_label(str(err), priority=1)
            return
        # Off retains already-shown review text; choosing another track must
        # discard the external file, including a parser result still in flight.
        if getattr(self, '_embedded_speech', False) or getattr(self, '_embedded_worker', None) or (
                track_id != -1 and track_id != getattr(self, "_subtitle_file_track", None)):
            self._set_subtitle_cues([])
        name = _("Off") if track_id == -1 else next(
            (name for tid, name in self._subtitle_tracks() if tid == track_id),
            _("Track {id}").format(id=track_id))
        self._update_status_label(_("Subtitles: {name}").format(name=name), priority=2)

    def _cycle_subtitle(self) -> None:
        tracks = [(-1, _("Off"))] + [track for track in self._subtitle_tracks() if track[0] >= 0]
        ids = [track_id for track_id, _name in tracks]
        try:
            current = self.player.video_get_spu()
        except Exception:
            current = -1
        self._select_subtitle(ids[(ids.index(current) + 1) % len(ids)] if current in ids else ids[0])

    def _on_subtitle_menu_open(self) -> None:
        menu = self.subtitle_menu
        for item in list(menu.GetMenuItems()):
            menu.DestroyItem(item)
        self._subtitle_menu_map = {}
        try:
            current = self.player.video_get_spu()
        except Exception:
            current = -1
        for track_id, name in [(-1, _("Off"))] + [t for t in self._subtitle_tracks() if t[0] >= 0]:
            item = menu.AppendRadioItem(wx.ID_ANY, name)
            item.Check(track_id == current)
            self._subtitle_menu_map[item.GetId()] = track_id

    def _on_subtitle_menu_select(self, event: wx.CommandEvent) -> None:
        track_id = self._subtitle_menu_map.get(event.GetId())
        if track_id is None:
            event.Skip()
            return
        self._select_subtitle(track_id)

    def _read_embedded_track(self, _event=None):
        from background_tasks import LatestTask
        from recording_media import subtitle_tracks, embedded_cues
        from subtitle_pipeline import TimedTextSource
        channel = getattr(self, "_episode_channel", {}) or {}
        path, recording_id = channel.get("local-recording", ""), channel.get("provider-id", "")
        if not path or Path(path).suffix.lower() not in (".mkv", ".mka") or self._manual_stop:
            self._navigation_message(_("Open a local Matroska recording to read its embedded subtitles."))
            return
        if getattr(self, "_embedded_worker", None) is not None:
            self._embedded_worker.close()
        worker = self._embedded_worker = LatestTask(wx.CallAfter)
        generation = self._vlc_generation

        def current():
            return not self._destroyed and self._vlc_generation == generation and self._embedded_worker is worker

        def finish_work():
            worker.close()
            if getattr(self, "_embedded_worker", None) is worker:
                self._embedded_worker = None

        def choose(rows, error):
            if not current():
                return
            if error or not rows:
                finish_work()
                self._navigation_message(str(error) if error else _("No embedded subtitle tracks were found."))
                return
            labels = [" — ".join(filter(None, (
                _("Track {id}").format(id=row["index"]), row["language"], row["title"], row["codec"],
                "" if row["readable"] else _("Unavailable for speech")))) for row in rows]
            dialog = ChoiceDialog(self, _("Choose a subtitle track for speech:"), _("Read Embedded Subtitle Track..."), labels)
            user_guide.set_help_topic(dialog, "subtitle-speech")
            try:
                if show_modal(dialog) != wx.ID_OK or not current() or dialog.GetSelection() < 0:
                    finish_work()
                    return
                track = rows[dialog.GetSelection()]
            finally:
                dialog.Destroy()
            if not track["readable"]:
                finish_work()
                self._navigation_message(_("This subtitle track cannot be read aloud."))
                return
            # Choosing a track replaces any external file and invalidates a
            # parser result still in flight. Captions continue playing visually.
            self._embedded_worker = None
            self._set_subtitle_cues([])
            self._embedded_worker = worker
            version = self._subtitle_generation

            def extract(canceled):
                cues = embedded_cues(path, track, canceled)
                if not cues or canceled():
                    return (), None
                source = TimedTextSource(cues, version + 1)
                return source.cues, source

            def loaded(result, failure):
                if not current() or version != self._subtitle_generation:
                    finish_work()
                    return
                finish_work()
                if failure or not result[0]:
                    self._navigation_message(str(failure) if failure else _("No subtitle text found in this file."))
                    return
                self._set_subtitle_cues(*result)
                self._embedded_speech = True
                self._subtitle_source_id = "embedded:" + str(track["index"])
                self._navigation_message(_("The selected subtitle track is ready for speech."))

            try:
                worker.submit(extract, loaded)
            except RuntimeError as error:
                finish_work()
                self._navigation_message(str(error))

        try:
            worker.submit(lambda canceled: subtitle_tracks(path, canceled, recording_id), choose)
        except RuntimeError as error:
            finish_work()
            self._navigation_message(str(error))

    def _load_subtitle_file(self, _event: wx.CommandEvent) -> None:
        if getattr(self, '_live_buffer_active', False):
            message_box(_("External subtitle files are not synchronized with the local live buffer. Use the stream's embedded subtitles."),
                        _("Subtitles"), wx.OK | wx.ICON_INFORMATION, parent=self)
            return
        with wx.FileDialog(self, _("Load Subtitle File"),
                           wildcard=_("Subtitle files (*.srt;*.ass;*.ssa;*.vtt)") + "|*.srt;*.ass;*.ssa;*.vtt",
                           style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as dlg:
            if dlg.ShowModal() != wx.ID_OK:
                return
            path = dlg.GetPath()
        try:
            previous_tracks = {tid for tid, _name in self._subtitle_tracks()}
            source_id = Path(path).resolve().as_uri()
            previous_binding = None
            bound_track = getattr(self, "_subtitle_file_track", None)
            if (source_id == getattr(self, "_subtitle_source_id", "")
                    and bound_track is not None and bound_track in previous_tracks
                    and self._subtitle_cues):
                # libVLC may reuse the same SPU ID for a file it already has.
                # Retain proof of that earlier binding, but reuse it only if
                # the new parser result has identical text AND cue timings.
                previous_binding = (bound_track, tuple(self._subtitle_cues))
            if self.player.add_slave(vlc.MediaSlaveType.subtitle, Path(path).as_uri(), True) != 0:
                raise RuntimeError(_("Could not load subtitle file."))
        except Exception as err:
            self._update_status_label(str(err), priority=1)
            return
        self._update_status_label(_("Subtitle file loaded: {name}").format(name=Path(path).name), priority=2)
        self._set_subtitle_cues([])
        self._subtitle_source_id = source_id
        self._subtitle_prior_track_ids = previous_tracks
        if Path(path).suffix.lower() not in subtitle_cues.SPEAKABLE_SUFFIXES:
            if self._speak_subtitles:
                self._update_status_label(_("Subtitle speech needs a supported text subtitle file."), priority=1)
            return
        generation = self._subtitle_generation

        def _read() -> None:
            if self._destroyed or generation != self._subtitle_generation:
                return
            prepared_source = None
            try:
                cues = subtitle_cues.load(path)
                if self._destroyed or generation != self._subtitle_generation:
                    return
                # Sorting, validation and the overlap index can be substantial
                # for a large file. Build them here, never in a GUI timer or
                # its delivery callback. Only this generation may adopt it.
                from subtitle_pipeline import TimedTextSource
                prepared_source = TimedTextSource(cues, generation + 1)
            except (OSError, ValueError):
                LOG.warning("Could not read subtitle cues from %s", path, exc_info=True)
                cues = []
            if not self._destroyed and generation == self._subtitle_generation:
                wx.CallAfter(self._on_subtitle_cues_loaded, generation, cues, previous_binding, prepared_source)

        threading.Thread(target=_read, name="subtitle-cues", daemon=True).start()

    def _on_subtitle_cues_loaded(self, generation: int, cues: List[subtitle_cues.Cue],
                                 previous_binding=None, prepared_source=None) -> None:
        if self._destroyed or generation != self._subtitle_generation:
            return
        if not cues:
            self._update_status_label(_("No subtitle text found in this file."), priority=1)
        self._set_subtitle_cues(cues, prepared_source)
        if previous_binding is not None and cues:
            track_id, previous_cues = previous_binding
            if (tuple(cues) == previous_cues
                    and track_id in {tid for tid, _name in self._subtitle_tracks()}):
                self._subtitle_file_track = track_id

    def _set_subtitle_cues(self, cues: Sequence[subtitle_cues.Cue], prepared_source=None) -> None:
        from subtitle_pipeline import TimedTextSource
        if not cues:
            worker = getattr(self, "_embedded_worker", None)
            if worker is not None:
                worker.close()
                self._embedded_worker = None
            self._embedded_speech = False
        next_generation = self._subtitle_generation + 1
        if prepared_source is not None:
            if (not isinstance(prepared_source, TimedTextSource)
                    or prepared_source.generation != next_generation
                    or (prepared_source.cues is not cues and prepared_source.cues != tuple(cues))):
                raise ValueError("prepared subtitle source does not match this file generation")
        else:
            prepared_source = TimedTextSource(cues, next_generation)
        self._subtitle_generation = next_generation
        self._subtitle_cues = cues
        self._subtitle_file_source = prepared_source
        self._cue_index = None
        self._last_cue_index = None
        self._review_cue_index = None
        self._subtitle_last_time = None
        if not cues:
            self._subtitle_source_id = ""
            self._subtitle_file_track = None
        sink = getattr(self, "_subtitle_sink", None)
        if sink is not None:
            sink.clear()
            for capability in ("timed_cues", "read_current", "read_previous"):
                sink.set_capability("built-in", capability, "available" if cues else "unverified")
        self.subtitle_label.SetLabel("")
        if cues:
            self._cue_timer.Start(150)
        else:
            self._cue_timer.Stop()

    def _on_cue_timer(self, _event: Optional[wx.TimerEvent] = None) -> None:
        if getattr(self, '_subtitle_timing_pending', False) and getattr(self, '_subtitle_timing_ms', 0):
            return
        pending = getattr(self, "_pending_media_seek", None)
        if pending is not None and pending.generation == getattr(self, "_vlc_generation", 0):
            return
        if getattr(self, "_destroyed", False):
            return
        sink = getattr(self, "_subtitle_sink", None)
        from subtitle_pipeline import PlaybackPosition, TimedTextSource
        try:
            spu = self.player.video_get_spu()
            source_id = getattr(self, "_subtitle_source_id", "")
            file_track = getattr(self, "_subtitle_file_track", None)
            embedded = getattr(self, "_embedded_speech", False)
            if not embedded and source_id and file_track is None and spu >= 0:
                # add_slave selects asynchronously. Bind only a newly added
                # track, never whichever embedded track was active before it.
                if spu not in self._subtitle_prior_track_ids:
                    self._subtitle_file_track = file_track = spu
            if source_id and file_track is not None and spu not in (-1, file_track):
                self._set_subtitle_cues([])
                return
            enabled = embedded or (spu != -1 and not (source_id and file_track is None))
            position = PlaybackPosition(
                position_ms=self.player.get_time(), paused=self._is_paused,
                subtitle_delay_ms=self.player.video_get_spu_delay() // 1000,
            )
            file_source = getattr(self, "_subtitle_file_source", None)
            if file_source is None:
                file_source = self._subtitle_file_source = TimedTextSource(
                    self._subtitle_cues, self._subtitle_generation)
            sample = file_source.sample(
                position, source="builtin-file", track=source_id, enabled=enabled)
            self._subtitle_generation = sample.snapshot.generation
            self._subtitle_last_time = position.subtitle_time_ms
            if sample.rewound:
                self._cue_index = None
            index = sample.index
            self._last_cue_index = sample.latest_index
            if self._last_cue_index is None:
                self._review_cue_index = None
            elif self._review_cue_index is not None and self._review_cue_index > self._last_cue_index:
                self._review_cue_index = self._last_cue_index
            if sink is not None:
                sink.on_snapshot(sample.snapshot)
        except Exception:
            return
        if index == self._cue_index:
            return
        self._cue_index = index
        if index is not None:
            self._last_cue_index = self._review_cue_index = index
        text = self._subtitle_cues[index].text if index is not None else ""
        self.subtitle_label.SetLabel(text)
        if not text and sink is None and self._on_cue_cb is not None:
            self._on_cue_cb(text="")
        # Issue #45, item 2: route through the shared manager when a cue sink
        # is set, instead of speaking directly. The visible label is kept,
        # but automatic speech goes through the manager/backend selection.
        if text and index is not None:
            cue = self._subtitle_cues[index]
            if sink is None and self._on_cue_cb is not None:
                self._on_cue_cb(
                    text=text,
                    start_ms=cue.start,
                    end_ms=cue.end,
                    source="builtin-file",
                    track=getattr(self, "_subtitle_source_id", ""),
                    generation=self._subtitle_generation,
                )
            elif sink is None and self._speak_subtitles and not self._is_paused:
                self._speak(self.subtitle_label, "subtitles")

    def _subtitle_review_text(self, step: int) -> str:
        """Move the review position by ``step`` cues and return what to say.

        Review never goes past the cue most recently shown, so it cannot read
        ahead of playback. ``step`` 0 reads the cue on screen, or the last one.
        """
        if not self._subtitle_cues:
            return _("No subtitle text to read. Load a supported subtitle file.")
        if self._last_cue_index is None:
            return _("No subtitle has been shown yet.")
        if step == 0:
            if self._cue_index is not None:
                self._review_cue_index = self._cue_index
                return self._subtitle_cues[self._cue_index].text
            self._review_cue_index = self._last_cue_index
            return _("Last subtitle: {text}").format(text=self._subtitle_cues[self._last_cue_index].text)
        current = self._review_cue_index if self._review_cue_index is not None else self._last_cue_index
        target = current + step
        if target < 0:
            return _("No earlier subtitle.")
        if target > self._last_cue_index:
            return _("No later subtitle.")
        self._review_cue_index = target
        return self._subtitle_cues[target].text

    def _read_current_subtitle(self) -> None:
        self._review_subtitle(0)

    def _review_subtitle(self, step: int) -> None:
        text = self._subtitle_review_text(step)
        sink = getattr(self, "_subtitle_sink", None)
        if sink is not None:
            sink.speak_review(text)
        else:
            live_announce.speak(text)

    def set_subtitle_sink(self, sink) -> None:
        """Bind this frame to one playback owner, including manual review."""
        self._subtitle_sink = sink
        self._on_cue_cb = sink.on_cue

    def set_speak_subtitles(self, enabled: bool) -> None:
        self._speak_subtitles = bool(enabled)
        self.speak_subtitles_item.Check(self._speak_subtitles)

    def _toggle_speak_subtitles(self) -> None:
        self._speak_subtitles = not self._speak_subtitles
        self.speak_subtitles_item.Check(self._speak_subtitles)
        if self._on_speak_subtitles_cb is not None:
            self._on_speak_subtitles_cb(self._speak_subtitles)
        if not self._speak_subtitles:
            message = _("Subtitle speech off")
        elif self._subtitle_cues:
            message = _("Subtitle speech on")
        else:
            message = _("Subtitle speech on. Load a subtitle file to hear subtitles.")
        self._update_status_label(message, priority=2)

    def _on_audio_track_menu_open(self, _event: Optional[wx.MenuEvent] = None) -> None:
        menu = self.audio_track_menu
        for item in list(menu.GetMenuItems()):
            menu.DestroyItem(item)
        self._audio_track_menu_map = {}
        tracks = self._get_audio_tracks()
        if not tracks:
            empty = menu.Append(wx.ID_ANY, _("No audio tracks available"))
            empty.Enable(False)
            return
        active = active_audio_track_index(
            tracks, self._current_audio_track_id(),
            getattr(self, "_wanted_audio_track_name", ""))
        for index, (tid, name) in enumerate(tracks):
            item = menu.AppendRadioItem(wx.ID_ANY, name)
            item.Check(index == active)
            self._audio_track_menu_map[item.GetId()] = tid

    def _on_audio_track_menu_select(self, event: wx.CommandEvent) -> None:
        track_id = self._audio_track_menu_map.get(event.GetId())
        if track_id is None:
            event.Skip()
            return
        self._select_audio_track(track_id, manual=True)

    # ------------------------------------------------------ preferred track
    def set_preferred_audio_tracks(
        self,
        keywords: Optional[Sequence[str]] = None,
        *,
        prefer_audio_description: Optional[bool] = None,
    ) -> None:
        """Update the preference while the player is open (Options changed)."""
        self._preferred_audio_tracks = [str(k) for k in (keywords or [])]
        if prefer_audio_description is not None:
            self._prefer_audio_description = bool(prefer_audio_description)
        # The hand-picked track is unaffected by preference changes; only
        # re-arm when the user has not chosen a track by hand for this stream,
        # so a preference change never overrides a deliberate selection.
        if self._wanted_audio_track_name is None:
            self._arm_audio_preference()

    def set_last_audio_track(self, name: str) -> None:
        """Set the hand-picked track from saved settings (main window only)."""
        self._last_manual_audio_track = str(name or "").strip()

    def set_channel_audio_track(self, name: str) -> None:
        """Tell the player which track this channel was last watched with.

        Called by the main window just before ``play()`` for every stream, with
        "" when nothing is remembered - otherwise the previous channel's track
        would leak into the next one.
        """
        name = str(name or "").strip()
        if name == getattr(self, "_channel_audio_track", ""):
            return
        self._channel_audio_track = name
        # No name means a channel with no memory: drop the old slot memory
        # with it, or the previous channel's slot would leak into this one.
        if not name:
            self._audio_track_fallback_index = None
        # Only re-arm when the user has not already chosen a track by hand for
        # the stream that is playing; a deliberate pick is never overridden.
        if self._wanted_audio_track_name is None:
            self._arm_audio_preference()

    def set_channel_audio_track_index(self, index) -> None:
        """Which track slot this channel was last watched on, when known.

        Names drift between connections while the slot does not, so the
        remembered position is the match that survives a rename. ``None``
        clears the memory. Only used when no name-based rule fires first.
        """
        if index is None:
            self._audio_track_fallback_index = None
            return
        try:
            index = int(index)
        except (TypeError, ValueError):
            return
        if index >= 0:
            self._audio_track_fallback_index = index

    def _begin_new_stream_audio_state(self) -> None:
        """Reset per-stream audio state, keeping the hand-picked track."""
        # The hand-picked track carries across streams: only the per-stream
        # selection state resets here.
        self._last_manual_audio_track = str(
            getattr(self, "_last_manual_audio_track", "") or "").strip()
        self._channel_audio_track = str(
            getattr(self, "_channel_audio_track", "") or "").strip()
        self._wanted_audio_track_name = None
        self._audio_track_label = ""
        self._audio_reapply_pending = False
        self._arm_audio_preference()

    def _preferred_audio_keywords(self) -> List[str]:
        # Most specific signal first. The track this channel was last watched
        # with was picked by hand while listening to this very channel, so it
        # beats every broader rule - including the audio-description checkbox,
        # which is a default for channels the user has not decided about.
        # After it: the audio-description guesses (when the checkbox is on and
        # nothing else applies), otherwise the track hand-picked on some other
        # channel - chosen while listening, so it beats a saved keyword - and
        # then the user's own wording.
        # The order itself lives in audio_tracks, shared with recordings, so a
        # recording keeps the track the player would have chosen.
        return ordered_preference_keywords(
            getattr(self, "_channel_audio_track", ""),
            prefer_audio_description=self._prefer_audio_description,
            last_manual=getattr(self, "_last_manual_audio_track", ""),
            preferred=self._preferred_audio_tracks,
        )

    def _arm_audio_preference(self) -> None:
        self._audio_preference_attempts = 0
        self._audio_preference_pending = bool(self._preferred_audio_keywords())

    def _maybe_apply_preferred_audio_track(self) -> None:
        """Switch to the preferred audio track once libVLC has published the list."""
        if not self._audio_preference_pending:
            return
        if self._wanted_audio_track_name is not None:
            # A manual choice (or an earlier match) wins; the reapply path owns it.
            self._audio_preference_pending = False
            return
        # _last_manual_audio_track is a match keyword, not a track id: without
        # tracks published there is nothing to select, so the retry loop owns it.
        if self._current_audio_track_id() is None:
            return
        keywords = self._preferred_audio_keywords()
        fallback_index = getattr(self, "_audio_track_fallback_index", None)
        if not keywords and fallback_index is None:
            # Nothing name-based to match and nothing remembered by position:
            # keep whatever track the stream starts on.
            self._audio_preference_pending = False
            return
        self._audio_preference_attempts += 1
        tracks = self._get_audio_tracks()
        if not tracks:
            if self._audio_preference_attempts >= self._max_audio_preference_attempts:
                self._audio_preference_pending = False
            return
        track_id = select_preferred_audio_track(
            tracks, keywords,
            fallback_index=fallback_index,
            prefer_ad=self._prefer_audio_description)
        if track_id is None:
            # Track lists can still be growing a second into playback, so keep
            # looking until the attempt budget runs out before giving up.
            if self._audio_preference_attempts >= self._max_audio_preference_attempts:
                self._audio_preference_pending = False
                LOG.debug("No audio track matched the preference %s", keywords)
            return
        self._audio_preference_pending = False
        if track_id == self._current_audio_track_id():
            name = next((n for tid, n in tracks if tid == track_id), "")
            self._wanted_audio_track_name = name or None
            self._audio_track_label = name
            self._update_status_label()
            return
        LOG.info("Applying preferred audio track %s", track_id)
        self._select_audio_track(track_id)

    def _maybe_reapply_audio_track(self) -> None:
        if not self._audio_reapply_pending or not self._wanted_audio_track_name:
            self._audio_reapply_pending = False
            return
        tracks = self._get_audio_tracks()
        if not tracks:
            # libVLC publishes the list a moment after Playing; checking once
            # dropped the chosen track on every reconnect.
            return
        self._audio_reapply_pending = False
        wanted = self._wanted_audio_track_name
        chosen = None
        for tid, name in tracks:
            if name == wanted:
                chosen = (tid, name)
                break
        if chosen is None:
            # The provider renamed the track between connections. The slot
            # usually does not drift, so the chosen track is re-applied by
            # position - and the label follows the name the provider now
            # uses, so the status line does not claim a track that is not
            # playing.
            index = self._audio_track_fallback_index
            if index is not None and 0 <= index < len(tracks):
                chosen = tracks[index]
        if chosen is None:
            return
        track_id, name = chosen
        try:
            self.player.audio_set_track(track_id)
        except Exception:
            LOG.debug("InternalPlayerFrame._maybe_reapply_audio_track: ignored exception", exc_info=True)
            return
        self._audio_track_label = name
        self._update_status_label()

    def _set_fullscreen(self, enable: bool) -> None:
        enable = bool(enable)
        if enable == self._fullscreen:
            return
        self._fullscreen = enable
        self.ShowFullScreen(enable, style=wx.FULLSCREEN_ALL)
        self.controls_panel.Show(not enable)
        self.fullscreen_btn.SetLabel(_("Exit Full Screen") if enable else _("Full Screen"))
        # The name has to follow the label: NVDA announces the name, so a
        # button that says "Exit Full Screen" and is named "Toggle Full
        # Screen" reads as two different buttons.
        self.fullscreen_btn.SetName(self.fullscreen_btn.GetLabel())
        self.Layout()
        wx.CallAfter(self.video_panel.SetFocus)

    def _on_toggle_fullscreen(self, _event: Optional[wx.Event] = None) -> None:
        self._set_fullscreen(not self._fullscreen)

    def _hide_player(self) -> None:
        # Keep playback running; just hide the window.
        try:
            self.Hide()
        except Exception:
            LOG.debug("InternalPlayerFrame._hide_player: ignored exception", exc_info=True)
        try:
            self._status_timer.Start(500)
        except Exception:
            LOG.debug("InternalPlayerFrame._hide_player: ignored exception", exc_info=True)

    def configure_vod_resume(self, config, save) -> None:
        self._resume_config = config
        self._resume_save = save

    def prepare_vod_resume(self, channel, *, position_ms=None) -> bool:
        if getattr(self, "_resume_config", None) is not None:
            self._save_resume_checkpoint(force=True)
        self._resume_prepared = None
        config = self._resume_config
        store_key = "recording_playback_bookmarks" if isinstance(channel, dict) and channel.get("local-recording") else "playback_bookmarks"
        entries, key = playback_resume.lookup(
            config.get(store_key) if isinstance(config, dict) else {}, channel)
        entry = entries.get(key)
        start = 0
        choice = None
        if entry is not None and position_ms is None:
            choice = choose_resume(self, entry["position_ms"])
            if choice == "cancel":
                return False
            if choice == "resume":
                start = entry["position_ms"]
            else:
                entries.pop(key, None)
        validate = getattr(self, "_resume_validate", None)
        if callable(validate) and not validate():
            raise RuntimeError(_("The playlists changed while checking this content. "
                                 "Reopen Continue Watching and try again."))
        # A modal question runs the event loop: checkpoint timers may have
        # updated other items meanwhile. Merge from the current config again.
        if isinstance(config, dict):
            entries, key = playback_resume.lookup(config.get(store_key), channel)
            if entry is not None and choice == "beginning":
                entries.pop(key, None)
        if isinstance(config, dict) and entries != config.get(store_key, {}):
            previous = config.get(store_key, {})
            config[store_key] = entries
            try:
                if callable(self._resume_save):
                    if self._resume_save() is False:
                        raise OSError(_("Could not save playback history changes."))
            except Exception:
                config[store_key] = previous
                raise
        # Don't assign the new item's identity to a still-playing old stream.
        # play() consumes this proposal only after the caller accepted it.
        self._resume_prepared = (key, start, playback_resume.metadata(channel))
        self._resume_prepared_store = store_key
        self._explicit_recording_start_ms = position_ms
        return True

    def _save_resume_checkpoint(self, force=False) -> None:
        if getattr(self, '_resume_history_write_pending', False):
            return
        pending = getattr(self, "_pending_media_seek", None)
        if pending is not None and pending.generation == getattr(self, "_vlc_generation", 0):
            return
        # prepare saved the outgoing stream already. A session stop during the
        # accepted handoff must not revive a cleared/migrated bookmark.
        if getattr(self, "_resume_prepared", None) is not None:
            return
        config = getattr(self, "_resume_config", None)
        store_key = getattr(self, "_resume_store", "playback_bookmarks")
        key = getattr(self, "_resume_key", "")
        if not isinstance(config, dict) or not key or getattr(self, "_current_stream_kind", "") != "vod":
            return
        if getattr(self, "_destroyed", False) or getattr(self, "_manual_stop", False):
            return
        now = time.monotonic()
        if not force and now - self._resume_last_save < 30:
            return
        try:
            if not self._has_seen_playing:
                return
            position, length = self.player.get_time(), self.player.get_length()
            # A failed/unfinished start-time seek must not overwrite the old bookmark.
            if self._resume_start_ms and position < self._resume_start_ms - 2000:
                if now - self._play_start_monotonic > 60:
                    self._resume_start_ms = 0
                    self._resume_last_save = now
                    self._update_status_label(_("The saved playback position could not be restored."), priority=2)
                return
            if self._resume_start_ms and position >= self._resume_start_ms - 2000:
                self._resume_start_ms = 0
            updated = playback_resume.checkpoint(
                config.get(store_key), key, position, length,
                info=getattr(self, "_resume_metadata", None))
            self._resume_last_save = now
            if updated != config.get(store_key, {}):
                previous = config.get(store_key, {})
                config[store_key] = updated
                try:
                    if callable(self._resume_save):
                        if self._resume_save() is False:
                            raise OSError(_("Could not save playback history changes."))
                    self._resume_save_failed = False
                except Exception as error:
                    config[store_key] = previous
                    notify = getattr(self, "_notify_box", None)
                    if not getattr(self, "_resume_save_failed", False) and callable(notify):
                        self._resume_save_failed = True
                        notify(_("The operation failed:\n{error}").format(error=error),
                               _("Recording Library") if store_key == "recording_playback_bookmarks" else _("Continue Watching"),
                               wx.OK | wx.ICON_ERROR)
                    raise
        except Exception:
            LOG.debug("Could not save playback checkpoint", exc_info=True)

    def configure_sleep_preferences(self, config, save):
        self._sleep_config, self._sleep_save = config, save
        value = config.get('sleep_fade_seconds', 5)
        self._sleep_fade_seconds = max(0, min(300, value)) if type(value) is int else 5

    def _set_sleep_gain(self, gain):
        self._sleep_gain = max(0.0, min(1.0, gain))
        self._sleep_volume_dirty = True
        native = getattr(self, '_vlc_generation', 0)
        countdown = self._sleep_countdown.generation
        def apply():
            if (self._destroyed or native != getattr(self, '_vlc_generation', 0)
                    or countdown != self._sleep_countdown.generation):
                return
            self.player.audio_set_volume(round(self._volume_value * self._sleep_gain))
            self.player.audio_set_mute(getattr(self, "_muted", False))
        self._vlc_call(apply)

    def _cancel_sleep_timer(self):
        self._sleep_countdown.set_minutes(0)
        pending = getattr(self, '_sleep_call', None)
        if pending is not None:
            pending.Stop()
        self._sleep_call = None
        self._sleep_fading = False
        if getattr(self, '_sleep_gain', 1.0) != 1.0 or getattr(self, '_sleep_volume_dirty', False):
            self._set_sleep_gain(1.0)

    def _configure_sleep_timer(self, _event=None):
        dlg = NumberEntryDialog(
            self, _("Stop built-in playback after 1–1440 minutes; enter 0 to cancel the timer."),
            _("Minutes:"), _("Sleep Timer"), self._sleep_countdown.remaining_minutes(), 0, 1440)
        user_guide.set_help_topic(dlg, "built-in-player")
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            minutes = dlg.GetValue()
        finally:
            dlg.Destroy()
        seconds = getattr(self, '_sleep_fade_seconds', 5)
        if minutes:
            dlg = NumberEntryDialog(self,
                _("Fade-out duration before stopping (seconds); 0 disables fading."),
                _("Seconds:"), _("Sleep Timer"), min(seconds, minutes * 60), 0, min(300, minutes * 60))
            user_guide.set_help_topic(dlg, "built-in-player")
            try:
                if dlg.ShowModal() != wx.ID_OK:
                    return
                seconds = dlg.GetValue()
            finally:
                dlg.Destroy()
        if self._sleep_call is not None:
            self._sleep_call.Stop()
        generation = self._sleep_countdown.set_minutes(minutes)
        self._sleep_fade_seconds = seconds
        self._sleep_fading = False
        restore = getattr(self, '_set_sleep_gain', None)
        if callable(restore):
            restore(1.0)
        config = getattr(self, '_sleep_config', None)
        if minutes and isinstance(config, dict):
            config['sleep_fade_seconds'] = seconds
            save = getattr(self, '_sleep_save', None)
            if callable(save):
                try:
                    save()
                except Exception:
                    LOG.debug('Could not save fade preference', exc_info=True)
        delay = max(1, minutes * 60000 - seconds * 1000)
        self._sleep_call = wx.CallLater(delay, self._expire_sleep_timer, generation) if minutes else None

    def _expire_sleep_timer(self, generation):
        if self._destroyed or generation != self._sleep_countdown.generation:
            return
        if self._sleep_countdown.take_due(generation):
            self._sleep_call = None
            self.stop(manual=True)
        elif self._sleep_countdown.deadline is not None:
            remaining = max(1, math.ceil((self._sleep_countdown.deadline - time.monotonic()) * 1000))
            seconds = getattr(self, '_sleep_fade_seconds', 0)
            gain = self._sleep_countdown.fade_gain(seconds)
            if gain < 1.0:
                self._set_sleep_gain(gain)
                if not getattr(self, '_sleep_fading', False):
                    self._sleep_fading = True
                    self._update_status_label(_("Playback volume is fading before the sleep timer stops it."), priority=2)
                delay = min(250, remaining)
            else:
                delay = max(1, remaining - seconds * 1000)
            self._sleep_call = wx.CallLater(delay, self._expire_sleep_timer, generation)

    def _quiesce(self) -> None:
        """Mark the player closed so nothing schedules more work on it."""
        InternalPlayerFrame._flush_channel_volume(self)
        if getattr(self, "_resume_config", None) is not None:
            self._save_resume_checkpoint(force=True)
        self._destroyed = True
        queue = getattr(self, "_recording_queue", None)
        if queue is not None and queue.playing:
            queue.stop()
        worker = getattr(self, "_embedded_worker", None)
        if worker is not None:
            worker.close()
        countdown = getattr(self, "_sleep_countdown", None)
        if countdown is not None:
            countdown.set_minutes(0)
        pending = getattr(self, "_sleep_call", None)
        if pending is not None:
            pending.Stop()
            self._sleep_call = None
        self._subtitle_cues = []
        sink = getattr(self, "_subtitle_sink", None)
        if sink is not None:
            sink.clear()
        self._allow_close = True
        # Without this the status timer's last tick - or an in-flight restart -
        # could reconnect the very stream we are tearing down.
        self._manual_stop = True
        self._pending_restart = False
        self._pending_xtream_refresh = False
        self._current_url = None
        try:
            self._status_timer.Stop()
        except Exception:
            LOG.debug("InternalPlayerFrame._quiesce: ignored exception", exc_info=True)
        try:
            # The cue timer asks libVLC for the subtitle position. It must not
            # tick while the player is being released: the call lands on a
            # released player, which is a native crash and not an exception
            # Python can catch.
            self._cue_timer.Stop()
        except Exception:
            LOG.debug("InternalPlayerFrame._quiesce: ignored exception", exc_info=True)

    def _release_vlc(self) -> None:
        """Stop playback and hand libVLC back. Blocking, idempotent, never raises.

        Every call here waits on libVLC's own threads, which is exactly why it
        must not run on the GUI thread while the machine is busy.
        """
        with self._teardown_guard:
            if self._vlc_released:
                return
            self._vlc_released = True
        ops = getattr(self, "_vlc_ops", None)
        if ops is not None:
            # Every queued or running switch sees it has been replaced and
            # never opens its stream; queued stops still run, so a hand-off
            # waiting on one is told the truth instead of being cancelled.
            self._vlc_generation = getattr(self, "_vlc_generation", 0) + 1
            ops.shutdown(wait=True)
        steps = (
            ("player.stop", getattr(self, "player", None), "stop"),
            ("player.release", getattr(self, "player", None), "release"),
            ("instance.release", getattr(self, "instance", None), "release"),
        )
        for label, target, method in steps:
            call = getattr(target, method, None) if target is not None else None
            if not callable(call):
                continue
            try:
                call()
            except Exception:
                LOG.debug("InternalPlayerFrame._release_vlc: %s ignored exception",
                          label, exc_info=True)

    def _release_vlc_in_background(self) -> None:
        """Run :meth:`_release_vlc` off the GUI thread, then destroy the frame."""
        def worker() -> None:
            self._release_vlc()
            try:
                wx.CallAfter(self._finish_destroy)
            except Exception:
                LOG.debug("InternalPlayerFrame._release_vlc_in_background: ignored exception",
                          exc_info=True)

        thread = threading.Thread(target=worker, name="VLCTeardown", daemon=True)
        self._teardown_thread = thread
        thread.start()

    def _await_vlc_teardown(self) -> None:
        """Wait, with a bound, for a background teardown already under way."""
        thread = self._teardown_thread
        if thread is None or thread is threading.current_thread():
            return
        thread.join(self._VLC_TEARDOWN_JOIN_SECONDS)
        if thread.is_alive():
            LOG.warning("libVLC teardown did not finish within %.0fs; continuing.",
                        self._VLC_TEARDOWN_JOIN_SECONDS)

    def _finish_destroy(self) -> bool:
        """Destroy the wx frame now that libVLC has let go of the video surface."""
        try:
            return wx.Frame.Destroy(self)
        except Exception:
            # Already gone - the app quit while the teardown was still running.
            LOG.debug("InternalPlayerFrame._finish_destroy: ignored exception", exc_info=True)
            return False

    def _exit_player(self) -> None:
        """Close the player window without blocking the rest of the app.

        libVLC's stop and release calls are synchronous: they wait for the
        demuxer and the HTTP access thread to unwind, and that wait grows with
        how busy the machine is - an EPG import saturating the disk and the
        network is exactly that. Running them on the GUI thread stops the
        message pump, so the whole application goes unresponsive (Windows greys
        it out and NVDA reports nothing) until libVLC is finished. Hand the
        window back at once instead and tear libVLC down on a worker thread; wx
        destroys the frame only once libVLC no longer owns the video panel.
        """
        if self._destroyed:
            return
        self._quiesce()
        # Hidden before the callback, so focus is back on the channel list the
        # moment the user presses the close key.
        try:
            self.Hide()
        except Exception:
            LOG.debug("InternalPlayerFrame._exit_player: ignored exception", exc_info=True)
        if self._on_close_cb:
            try:
                self._on_close_cb()
            except Exception:
                LOG.debug("InternalPlayerFrame._exit_player: ignored exception", exc_info=True)
        self._release_vlc_in_background()

    def _on_close(self, event: wx.CloseEvent) -> None:
        # Closing the window means "stop this channel". When the app hid the
        # player deliberately (show_player_on_enter off), a Hide is not a Close,
        # so nothing here runs for it; but a real user close always stops
        # playback, even while the frame is disabled for accessibility.
        if not self._allow_close and event.CanVeto():
            self._exit_player()
            return
        # A close that cannot be vetoed is wx destroying this frame as soon as
        # the handler returns, so libVLC has to be finished with the video
        # surface before we let it through.
        self._quiesce()
        self._await_vlc_teardown()
        self._release_vlc()
        if self._on_close_cb:
            try:
                self._on_close_cb()
            except Exception:
                LOG.debug("InternalPlayerFrame._on_close: ignored exception", exc_info=True)
        event.Skip()

    def Destroy(self) -> bool:
        # Called by the app on quit, and by wx while tearing the window
        # hierarchy down. Both destroy the video panel straight after, so a
        # teardown started by _exit_player has to be joined first.
        self._quiesce()
        self._await_vlc_teardown()
        self._release_vlc()
        return super().Destroy()


__all__ = [
    "InternalPlayerFrame",
    "InternalPlayerUnavailableError",
    "_VLC_IMPORT_ERROR",
]
