"""Catch-up return, Player menu state, update messages and download windows.

* Closing the built-in player on a catch-up programme reopens that channel's
  catch-up list on the programme that was playing; a live channel never does.
* The Player menu (menu bar and tray) is greyed out while the built-in player
  has nothing loaded.
* The update progress dialog is handed each message once, so NVDA is not cut
  off and restarted by an identical re-set on every tick.
* Escape and Alt+F4 hide a download window without cancelling it, and
  View > Show Downloads brings the windows back, cycling through several.
"""
import inspect
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

wx = pytest.importorskip("wx")

import main  # noqa: E402
from subtitle_session import SubtitleSessionController  # noqa: E402
from subtitle_speech import SubtitleSpeechManager  # noqa: E402


@pytest.fixture(scope="module")
def wx_app():
    try:
        app = wx.App()
    except Exception as exc:  # pragma: no cover - headless CI without a display
        pytest.skip(f"no usable display for wxPython: {exc}")
    yield app


class _Item:
    def __init__(self):
        self.enabled = None

    def Enable(self, value=True):
        self.enabled = bool(value)


_BOUND = (
    "_internal_player_has_media",
    "_sync_player_controls_menu",
    "_on_internal_player_closed",
    "_show_catchup_downloads",
)


def _client(**attrs):
    attrs.setdefault("_subtitle_session", SubtitleSessionController(SubtitleSpeechManager(lambda text: None)))
    client = types.SimpleNamespace(**attrs)
    for name in _BOUND:
        setattr(client, name, getattr(main.IPTVClient, name).__get__(client))
    return client


# ------------------------------------------------------------- Player menu

def _loaded_frame(**overrides):
    values = dict(_destroyed=False, _current_url="http://host/live.m3u8",
                  _last_resolved_url="http://host/live.m3u8")
    values.update(overrides)
    return types.SimpleNamespace(**values)


def test_player_menu_is_greyed_out_with_nothing_loaded():
    items = tuple(_Item() for _ in range(4))
    client = _client(_player_control_items=items, _internal_player_frame=None)
    client._sync_player_controls_menu()
    assert [item.enabled for item in items] == [False] * 4


def test_player_menu_is_available_while_a_stream_is_loaded():
    items = tuple(_Item() for _ in range(4))
    # Stopped, but with a stream to resume: still something to control.
    frame = _loaded_frame(_current_url=None)
    client = _client(_player_control_items=items, _internal_player_frame=frame)
    client._sync_player_controls_menu()
    assert [item.enabled for item in items] == [True] * 4


def test_player_menu_ignores_a_destroyed_player():
    client = _client(_internal_player_frame=_loaded_frame(_destroyed=True))
    assert client._internal_player_has_media() is False


def test_tray_player_controls_follow_the_player(wx_app):
    tray = main.TrayIcon
    for loaded in (False, True):
        fake = types.SimpleNamespace(
            TBMENU_RESTORE=tray.TBMENU_RESTORE,
            TBMENU_EXIT=tray.TBMENU_EXIT,
            TBMENU_PLAYER_SHOW=tray.TBMENU_PLAYER_SHOW,
            TBMENU_PLAYER_TOGGLE=tray.TBMENU_PLAYER_TOGGLE,
            TBMENU_PLAYER_STOP=tray.TBMENU_PLAYER_STOP,
            TBMENU_CAST=tray.TBMENU_CAST,
            TBMENU_RECORD_STOP=tray.TBMENU_RECORD_STOP,
            on_record_stop=None,
            parent=types.SimpleNamespace(_internal_player_has_media=lambda loaded=loaded: loaded),
        )
        menu = tray.CreatePopupMenu(fake)
        try:
            submenu = next(item.GetSubMenu() for item in menu.GetMenuItems()
                           if item.GetSubMenu())
            states = [item.IsEnabled() for item in submenu.GetMenuItems()
                      if not item.IsSeparator()]
            assert states == [loaded] * 4
        finally:
            menu.Destroy()


# ------------------------------------------------------ Catch-up return

def test_closing_a_catchup_playback_reopens_its_list(monkeypatch):
    queued = []
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: queued.append((fn, a)))
    target = {"channel": {"name": "TVP 1"}, "start": "20260910183000"}
    client = _client(
        _internal_player_frame=object(),
        _internal_player_stream_kind="catchup",
        _catchup_return=target,
        _return_to_catchup_list=lambda _ret: None,
    )
    client._builtin_subtitle_token = client._subtitle_session.activate_session("builtin-file")
    client._on_internal_player_closed()
    assert client._subtitle_session.session_token is None
    assert queued == [(client._return_to_catchup_list, (target,))]
    assert client._catchup_return is None
    assert client._internal_player_frame is None
    assert client._internal_player_stream_kind == "live"


def test_the_catchup_download_does_not_carry_the_credentials_to_another_host(monkeypatch):
    """The direct archive file can live on another host.

    The provider redirected there, and ffmpeg was handed the channel's
    cookie for it: the provider's own credential went to a stranger.
    """
    import datetime

    import main as appmod

    monkeypatch.setattr(
        appmod.catchup_direct, "direct_download_url",
        lambda url, windows, headers=None, timeout=6.0:
        "https://cdn.example.test/index-20260907190000-1800.mp4")

    started = {}
    monkeypatch.setattr(appmod.wx, "CallAfter", lambda fn, *a, **k: started.update(
        {"url": a[0], "headers": a[6]}))

    client = types.SimpleNamespace(
        _parse_epg_time=lambda value: datetime.datetime(
            2026, 9, 7, 19, 0, tzinfo=datetime.timezone.utc),
        _padded_catchup_window=lambda show: None,
        _recording_audio_choice=lambda *a, **k: None,
        _start_catchup_recording=lambda *a, **k: None,
    )
    channel = {"name": "Sky Mix", "http-cookie": "session=secret",
               "http-user-agent": "ChannelUA"}

    appmod.IPTVClient._begin_catchup_download(
        client, channel, "http://provider.invalid/live.ts", "Evening News", "key",
        {"start": "20260907190000", "end": "20260907200000"}, 1800, "provider_mkv",
        None, None)

    assert started["url"] == "https://cdn.example.test/index-20260907190000-1800.mp4"
    assert "cookie" not in started["headers"], "the credential followed the redirect"
    # The headers that are not credentials still travel.
    assert started["headers"].get("user-agent") == "ChannelUA"


def test_closing_a_live_playback_does_not_reopen_catchup(monkeypatch):
    queued = []
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: queued.append(fn))
    client = _client(
        _internal_player_stream_kind="live",
        _catchup_return={"channel": {"name": "TVP 1"}, "start": "x"},
        _return_to_catchup_list=lambda _ret: None,
    )
    client._builtin_subtitle_token = client._subtitle_session.activate_session("builtin-file")
    client._on_internal_player_closed()
    assert client._subtitle_session.session_token is None
    assert queued == []
    # A stale return target must not fire on some later close either.
    assert client._catchup_return is None


def _returning_client(opened, **overrides):
    values = dict(
        IsBeingDeleted=lambda: False,
        IsShown=lambda: True,
        _modal_box_is_open=lambda: False,
        _internal_player_has_media=lambda: False,
        _open_catchup_dialog=lambda channel, select_start="": opened.append((channel, select_start)),
    )
    values.update(overrides)
    return types.SimpleNamespace(**values)


def test_return_opens_the_list_on_the_played_programme():
    opened = []
    client = _returning_client(opened)
    main.IPTVClient._return_to_catchup_list(
        client, {"channel": {"name": "TVP 1"}, "start": "20260910183000"})
    assert opened == [({"name": "TVP 1"}, "20260910183000")]


def test_catchup_list_lookup_runs_off_the_gui_thread(monkeypatch):
    # The fuzzy channel match and recent-programmes query take seconds over a
    # large guide (and longer while an EPG import saturates the disk). On the
    # GUI thread that freezes the app and NVDA with it - the failure the
    # search path documents - so the lookup must go through the EPG executor
    # and the dialog must arrive via CallAfter, like View EPG already does.
    queued = []
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: queued.append((fn, a)))
    fetched = []
    submitted = []

    class _Executor:
        def submit(self, fn):
            submitted.append(fn)

    client = _client(
        _catchup_dialog_open=False,
        _epg_executor=_Executor(),
        _get_catchup_programmes=lambda channel: fetched.append(channel) or ["programme"],
        _show_catchup_dialog=lambda *a: None,
    )
    main.IPTVClient._open_catchup_dialog(client, {"name": "TVP 1"}, "20260910183000")
    assert fetched == []        # nothing queried on the calling (UI) thread
    assert len(submitted) == 1  # the lookup was queued to the executor instead
    submitted[0]()
    assert fetched == [{"name": "TVP 1"}]
    assert queued == [(client._show_catchup_dialog,
                       ({"name": "TVP 1"}, ["programme"], "20260910183000"))]
    # A second press while the first lookup is still in flight (the flag is
    # only cleared by _show_catchup_dialog's finally) queues nothing.
    main.IPTVClient._open_catchup_dialog(client, {"name": "TVP 1"})
    assert len(submitted) == 1


def test_catchup_lookup_failure_reports_error_and_allows_retry(monkeypatch):
    queued, shown, submitted = [], [], []
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a: queued.append((fn, a)))

    def fail(_channel):
        raise RuntimeError("lookup failed")

    client = _client(
        _catchup_dialog_open=False,
        _epg_executor=types.SimpleNamespace(submit=submitted.append),
        _get_catchup_programmes=fail,
        _show_or_queue_message_box=lambda *args: shown.append(args),
    )
    main.IPTVClient._open_catchup_dialog(client, {"name": "TVP 1"})
    submitted.pop()()
    assert client._catchup_dialog_open
    assert len(queued) == 1
    queued.pop()[0]()
    assert not client._catchup_dialog_open
    assert shown == [("EPG Not Available", "Catch-up", wx.OK | wx.ICON_ERROR)]
    main.IPTVClient._open_catchup_dialog(client, {"name": "TVP 1"})
    assert len(submitted) == 1


def test_catchup_executor_rejection_reports_error_and_allows_retry():
    shown = []

    def reject(_fn):
        raise RuntimeError("executor stopped")

    client = _client(
        _catchup_dialog_open=False,
        _epg_executor=types.SimpleNamespace(submit=reject),
        _show_or_queue_message_box=lambda *args: shown.append(args),
    )
    main.IPTVClient._open_catchup_dialog(client, {"name": "TVP 1"})
    assert not client._catchup_dialog_open
    assert shown == [("EPG Not Available", "Catch-up", wx.OK | wx.ICON_ERROR)]


def test_a_broken_epg_database_is_an_error_not_an_empty_list(monkeypatch):
    """The lookup used to swallow every database error.

    A locked or corrupt EPG database was reported as "no catch-up programmes
    are available for this channel", and the error path the caller has for it
    could never run.
    """
    class BrokenDatabase:
        def __init__(self, *_args, **_kwargs):
            raise RuntimeError("database is locked")

    monkeypatch.setattr(main, "EPGDatabase", BrokenDatabase)
    client = _client()

    with pytest.raises(RuntimeError):
        main.IPTVClient._get_catchup_programmes(client, {"name": "TVP 1"})


@pytest.mark.parametrize("override", [
    {"IsShown": lambda: False},                        # minimized to the tray
    {"_suppress_recording_notifications": True},       # the app is quitting
    {"_modal_box_is_open": lambda: True},              # something else is asking
    {"_internal_player_has_media": lambda: True},      # something is playing
])
def test_return_stays_quiet_when_it_would_intrude(override):
    opened = []
    client = _returning_client(opened, **override)
    main.IPTVClient._return_to_catchup_list(client, {"channel": {}, "start": ""})
    assert opened == []


def test_return_does_not_stack_on_another_dialog(monkeypatch):
    opened = []
    monkeypatch.setattr(main, "_modal_dialog_is_open", lambda: True)
    client = _returning_client(opened)
    main.IPTVClient._return_to_catchup_list(client, {"channel": {"name": "TVP 1"}, "start": ""})
    assert opened == []


# ------------------------------------------- Catch-up download error boxes
#
# Download closes the catch-up list to start, so a box about that download
# used to leave the user at the channel list instead of on the programme.

TVP = {"name": "TVP 1"}
AIRED = "20260910183000"


def _failed_download(stderr):
    return types.SimpleNamespace(
        id=7, out_path="C:/rec/news.mkv", stopped_by_user=False, stderr_tail=stderr,
        title="News", fmt="provider_mkv",
        metadata={"channel": dict(TVP), "programme_start": AIRED,
                  "programme_end": "20260910192500", "duration": 3300.0})


def _download_client(returned, **overrides):
    values = dict(
        config={},
        _catchup_downloads={},
        _maybe_shutdown_after_recordings=lambda: None,
        _recording_failure_detail=lambda _rec: "",
        _catchup_download_is_truncated=lambda _rec: False,
        _maybe_retry_catchup_download=lambda *a, **k: False,
        _modal_box_is_open=lambda: False,
        _show_or_queue_message_box=lambda *a: None,
        _return_to_catchup_list=lambda target: returned.append(target),
    )
    values.update(overrides)
    client = types.SimpleNamespace(**values)
    for name in ("_padded_catchup_window",):
        setattr(client, name, inspect.getattr_static(main.IPTVClient, name).__get__(client, main.IPTVClient))
    client._return_to_catchup_after_download = types.MethodType(
        main.IPTVClient._return_to_catchup_after_download, client)
    return client


def test_a_failed_download_goes_back_to_its_programme(monkeypatch):
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))
    returned = []
    client = _download_client(returned)
    main.IPTVClient._catchup_download_finished(
        client, _failed_download(["[error] Server returned 403 Forbidden"]), 1)
    assert returned == [{"channel": TVP, "start": AIRED}]


def test_a_failure_queued_behind_another_box_stays_put(monkeypatch):
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))
    returned = []
    client = _download_client(returned, _modal_box_is_open=lambda: True)
    main.IPTVClient._catchup_download_finished(
        client, _failed_download(["[error] boom"]), 1)
    assert returned == []


def test_a_download_being_retried_does_not_go_back_yet(monkeypatch):
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))
    returned = []
    client = _download_client(returned, _maybe_retry_catchup_download=lambda *a, **k: True)
    main.IPTVClient._catchup_download_finished(
        client, _failed_download(["[error] Server returned 403 Forbidden"]), 1)
    assert returned == []


def test_a_cancelled_download_goes_back_to_its_programme(monkeypatch):
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))
    returned = []
    rec = _failed_download([])
    rec.stopped_by_user = True
    client = _download_client(returned)
    main.IPTVClient._catchup_download_finished(client, rec, 0)
    assert returned == [{"channel": TVP, "start": AIRED}]


@pytest.mark.parametrize("output", ["missing", "missing-with-conflict", "empty", "directory", "timed-out", "complete", "kept-part"])
def test_clean_archive_exit_requires_usable_output(tmp_path, monkeypatch, output):
    import recorder

    messages, returned, closed = [], [], []
    client = _download_client(returned, _show_or_queue_message_box=lambda *args: messages.append(args))
    rec = _failed_download([])
    final = tmp_path / "archive.mkv"
    partial = tmp_path / "archive.mkv.part"
    rec.partial_path = str(partial)
    rec.out_path = str(final)
    rec.finalize_timed_out = output == "timed-out"
    if output in {"complete", "kept-part"}:
        partial.write_bytes(b"downloaded media")
    elif output == "empty":
        partial.touch()
    elif output == "directory":
        partial.mkdir()
    if output in {"kept-part", "missing-with-conflict", "timed-out"}:
        final.write_bytes(b"independent recording")
    recorder.RecordingManager()._settle_partial_output(rec, 0)
    client._catchup_retry_state = {rec.id: 1}
    client._catchup_downloads[rec.id] = types.SimpleNamespace(notify_recording_finished=lambda: closed.append(True))
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args, **kwargs: fn(*args, **kwargs))

    main.IPTVClient._catchup_download_finished(client, rec, 0)

    assert closed == [True] and not client._catchup_retry_state
    (message, _, style), = messages
    if output in {"complete", "kept-part"}:
        assert message.startswith("Download complete:")
        assert rec.out_path in message
        assert returned == []
        if output == "kept-part":
            assert final.read_bytes() == b"independent recording"
            assert partial.read_bytes() == b"downloaded media"
    else:
        assert "No usable download file was created." in message
        assert style & main.wx.ICON_ERROR
        assert returned == [{"channel": TVP, "start": AIRED}]
        if output in {"missing-with-conflict", "timed-out"}:
            assert final.read_bytes() == b"independent recording"


def test_a_download_that_cannot_be_prepared_goes_back_too(monkeypatch):
    monkeypatch.setattr(main.wx, "MessageBox", lambda *a, **k: main.wx.OK)
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))
    returned = []

    def refuse(_channel, _show):
        raise main.ProviderError("no archive")

    client = _download_client(
        returned,
        _parse_epg_time=lambda _value: main.datetime.datetime(2026, 9, 10, 18, 30),
        _resolve_show_url=refuse,
    )
    main.IPTVClient._download_catchup_programme(
        client, dict(TVP), {"start": AIRED, "end": "20260910192500"})
    assert returned == [{"channel": TVP, "start": AIRED}]


# ------------------------------------------- Cancelling a download retry
#
# Reported: answering Yes to "really cancel?" still let the retry run. The
# question easily outlasts the 2-second retry delay, so by then the timer had
# fired and Cancel had nothing left to stop.

def _retrying_client():
    client = main.IPTVClient.__new__(main.IPTVClient)
    client._catchup_retry_state = {}
    client._catchup_retry_timers = {}
    client._catchup_downloads = {}
    client.recorder = types.SimpleNamespace(
        stop=lambda *a, **k: None, is_recording=lambda _key: False,
        start=lambda *a, **k: pytest.fail("a cancelled retry started a download"))
    return client


def test_cancel_before_the_retry_fires_starts_nothing(monkeypatch):
    client = _retrying_client()
    rec = types.SimpleNamespace(
        id=4, key="catchup:k", url="http://u/direct.mp4", title="News", fmt="provider_mkv",
        stopped_by_user=False, stderr_tail=["[error] Server returned 403 Forbidden"],
        metadata={"hls_url": "http://u/index.m3u8"})
    scheduled = []
    monkeypatch.setattr(main, "_schedule_retry", lambda fn, delay: scheduled.append(fn) or None)
    assert main.IPTVClient._maybe_retry_catchup_download(
        client, rec, rc=1, channel=dict(TVP),
        show={"start": AIRED, "end": "20260910192500"}, duration=60.0, fmt="provider_mkv")

    main.IPTVClient._cancel_catchup_download(client, 4)
    begun = []
    monkeypatch.setattr(client, "_begin_catchup_download", lambda *a, **k: begun.append(a))
    scheduled[0]()

    assert begun == []


def test_cancel_while_the_retry_is_probing_starts_nothing():
    client = _retrying_client()
    # Cancel already dropped attempt 4's budget; the probe then reports back.
    main.IPTVClient._start_catchup_recording(
        client, "http://u/direct.mp4", "News - TVP 1", "catchup:k",
        {"start": AIRED, "end": "20260910192500"}, 60.0, "provider_mkv", {},
        dict(TVP), "http://u/index.m3u8", 4)
    assert client._catchup_downloads == {}


def test_catchup_list_opens_on_the_given_programme(wx_app):
    progs = [
        {"title": "A", "start": "20260910160000", "end": "20260910170000"},
        {"title": "B", "start": "20260910183000", "end": "20260910192500"},
    ]
    dlg = main.CatchupDialog(None, "TVP 1", progs, initial_start="20260910183000")
    try:
        assert dlg.listbox.GetSelection() == 1
    finally:
        dlg.Destroy()
    dlg = main.CatchupDialog(None, "TVP 1", progs, initial_start="gone")
    try:
        assert dlg.listbox.GetSelection() == 0
    finally:
        dlg.Destroy()


# -------------------------------------------------------- Download windows

def test_show_downloads_cycles_through_the_windows():
    revealed = []

    class Window:
        def __init__(self, name):
            self.name, self.active = name, False

        def IsShown(self):
            return True

        def IsActive(self):
            return self.active

        def reveal(self):
            revealed.append(self.name)

    first, second = Window("first"), Window("second")
    client = _client(_catchup_downloads={1: first, 2: second})
    client._show_catchup_downloads()
    assert revealed == ["first"]
    first.active = True
    client._show_catchup_downloads()
    assert revealed == ["first", "second"]
    first.active, second.active = False, True
    client._show_catchup_downloads()
    assert revealed[-1] == "first"
    _client(_catchup_downloads={})._show_catchup_downloads()  # nothing to show


def _download_window(tmp_path, on_cancel):
    log_path = tmp_path / "rec.log"
    log_path.write_text("", encoding="utf-8")
    rec = types.SimpleNamespace(title="Ojciec Mateusz 35", log_path=str(log_path),
                                written_path=str(tmp_path / "out.mkv"))
    return main.CatchupDownloadDialog(None, rec, duration=3300.0, on_cancel=on_cancel)


def test_escape_and_alt_f4_hide_the_window_and_keep_downloading(wx_app, tmp_path, monkeypatch):
    monkeypatch.setattr(main, "message_box",
                        lambda *a, **k: pytest.fail("closing the window asked to cancel"))
    cancelled = []
    dlg = _download_window(tmp_path, lambda: cancelled.append(True))
    try:
        # Escape must not be routed to the Cancel button.
        assert dlg.cancel_btn.GetId() != wx.ID_CANCEL
        dlg.Show()
        dlg._on_char_hook(types.SimpleNamespace(GetKeyCode=lambda: wx.WXK_ESCAPE,
                                                Skip=lambda: None))
        assert not dlg.IsShown()
        dlg.reveal()
        assert dlg.IsShown()
        vetoed = []
        dlg._on_close(types.SimpleNamespace(CanVeto=lambda: True,
                                            Veto=lambda: vetoed.append(True),
                                            Skip=lambda: None))
        assert vetoed == [True]
        assert not dlg.IsShown()
        assert cancelled == []
    finally:
        dlg._timer.Stop()
        dlg.Destroy()


def test_cancel_button_still_asks_before_stopping(wx_app, tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr(main, "message_box",
                        lambda *a, **k: asked.append(a) or main.wx.NO)
    cancelled = []
    dlg = _download_window(tmp_path, lambda: cancelled.append(True))
    try:
        dlg._cancel_download()
        assert len(asked) == 1
        assert cancelled == []
    finally:
        dlg._timer.Stop()
        dlg.Destroy()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows taskbar style")
def test_download_window_has_its_own_taskbar_button(wx_app, tmp_path):
    import ctypes
    user32 = ctypes.WinDLL("user32")
    get_style = getattr(user32, "GetWindowLongPtrW", None) or user32.GetWindowLongW
    get_style.restype = ctypes.c_ssize_t
    get_style.argtypes = [ctypes.c_void_p, ctypes.c_int]
    dlg = _download_window(tmp_path, lambda: None)
    try:
        style = get_style(ctypes.c_void_p(int(dlg.GetHandle())), -20)
        assert style & 0x00040000  # WS_EX_APPWINDOW
    finally:
        dlg._timer.Stop()
        dlg.Destroy()
