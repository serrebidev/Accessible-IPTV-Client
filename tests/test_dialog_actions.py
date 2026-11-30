"""Behaviour (not just construction) of the dialogs the user drives by keyboard.

Regression cover for a batch of reports:

* Enter on a catch-up programme did nothing, because a wx.Dialog consumes Enter
  before the focused control ever sees an ``EVT_KEY_DOWN``.
* "Schedule Recording" was only reachable as a button, never from the row's own
  context menu (right-click / Shift+F10 / Applications key).
* The Playlist Manager opened with focus on the "Add File" button, so a screen
  reader user had to tab past the whole button row to hear their playlists.
* The read-only stream-URL field under the channel list is now optional.
* The built-in player can start and stop a recording of what it is playing.
"""
import os
import pathlib
import sys
import threading
import time
import types
from typing import Any

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

wx = pytest.importorskip("wx")

import main as appmod  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
import playlist as playlistmod  # noqa: E402

CatchupDialog: Any = appmod.CatchupDialog
ChannelEPGDialog: Any = appmod.ChannelEPGDialog
CastDiscoveryDialog: Any = appmod.CastDiscoveryDialog
WhatsOnNowDialog: Any = appmod.WhatsOnNowDialog
IPTVClient: Any = appmod.IPTVClient
PlaylistManagerDialog: Any = playlistmod.PlaylistManagerDialog
EPGManagerDialog: Any = playlistmod.EPGManagerDialog
SourceNamesMixin: Any = playlistmod._SourceNamesMixin


@pytest.fixture(scope="module")
def wx_app():
    try:
        app = wx.App()
    except Exception as exc:  # pragma: no cover - headless CI without a display
        pytest.skip(f"no usable display for wxPython: {exc}")
    yield app


@pytest.fixture
def host(wx_app):
    frame = wx.Frame(None, title="dialog action host")
    yield frame
    frame.Destroy()


def _char_hook(key):
    event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    event.SetKeyCode(key)
    return event


def _capture_menu(monkeypatch, ctrl, captured):
    """Record a popped-up menu's items. The menu itself is destroyed right
    after ``PopupMenu`` returns, so read it inside the stub, not afterwards."""
    def popup(_self, menu, *_args):
        captured.extend((item.GetItemLabelText(), item.IsEnabled())
                        for item in menu.GetMenuItems())
        return True

    monkeypatch.setattr(type(ctrl), "PopupMenu", popup)


# --------------------------------------------------------------------------- #
# Catch-up: Enter opens the programme
# --------------------------------------------------------------------------- #
_CATCHUP_PROGRAMMES = [
    {"title": "Evening News", "start": "20260907190000", "end": "20260907200000"},
    {"title": "Late Film", "start": "20260907200000", "end": "20260907220000"},
]


def test_catchup_enter_opens_the_selected_programme(host):
    dlg = CatchupDialog(host, "Sky Mix", _CATCHUP_PROGRAMMES)
    ended = []
    dlg.EndModal = lambda code: ended.append(code)  # type: ignore[assignment]
    try:
        dlg.listbox.SetSelection(1)
        dlg.listbox.GetEventHandler().ProcessEvent(_char_hook(wx.WXK_RETURN))
        assert ended == [wx.ID_OK]
        assert dlg.get_selection()["title"] == "Late Film"
    finally:
        dlg.Destroy()


def test_catchup_buttons_are_out_of_the_tab_chain(host):
    """No Open/Download buttons: Enter opens, the context menu downloads."""
    dlg = CatchupDialog(host, "Sky Mix", _CATCHUP_PROGRAMMES)
    try:
        assert not hasattr(dlg, "open_btn")
        assert not hasattr(dlg, "download_btn")
        buttons = [w for w in dlg.GetChildren() if isinstance(w, wx.Button)]
        panel = [w for w in dlg.GetChildren() if isinstance(w, wx.Panel)][0]
        buttons += [w for w in panel.GetChildren() if isinstance(w, wx.Button)]
        labels = [b.GetLabel() for b in buttons]
        assert all("Open" != label for label in labels), labels
        assert all("Download" != label for label in labels), labels
    finally:
        dlg.Destroy()


def test_catchup_selection_shows_in_the_description_field(host):
    """Tab from the list lands on the highlighted programme's description."""
    programmes = [
        dict(_CATCHUP_PROGRAMMES[0], description="News with a full description."),
        dict(_CATCHUP_PROGRAMMES[1], description=""),
    ]
    dlg = CatchupDialog(host, "Sky Mix", programmes)
    try:
        dlg.listbox.SetSelection(0)
        dlg._update_description()
        assert dlg.description_field.GetValue() == "News with a full description."
        dlg.listbox.SetSelection(1)
        dlg._update_description()
        assert dlg.description_field.GetValue() != "News with a full description."
        assert dlg.description_field.GetName() == "Episode description"
    finally:
        dlg.Destroy()


def test_catchup_plain_keys_do_not_activate(host):
    dlg = CatchupDialog(host, "Sky Mix", _CATCHUP_PROGRAMMES)
    ended = []
    dlg.EndModal = lambda code: ended.append(code)  # type: ignore[assignment]
    try:
        for key in (wx.WXK_DOWN, wx.WXK_TAB, wx.WXK_MENU, ord("A")):
            dlg.listbox.GetEventHandler().ProcessEvent(_char_hook(key))
        assert ended == []
    finally:
        dlg.Destroy()


# --------------------------------------------------------------------------- #
# "Schedule Recording" in the EPG row context menus
# --------------------------------------------------------------------------- #
_EPG_PROGRAMMES = [
    {"title": "Evening News", "start": "20260907190000", "end": "20260907200000",
     "description": "The day in review.", "channel_name": "Sky Mix"},
]


def test_channel_epg_context_menu_offers_schedule_recording(host, monkeypatch):
    scheduled = []
    channel = {"name": "Sky Mix"}
    dlg = ChannelEPGDialog(host, "Sky Mix", _EPG_PROGRAMMES,
                           schedule_callback=lambda ch, prog: scheduled.append((ch, prog)),
                           channel=channel)
    try:
        captured = []
        _capture_menu(monkeypatch, dlg.list_ctrl, captured)
        dlg._show_context_menu()
        assert ("Schedule Recording", True) in captured

        dlg._on_schedule(None)
        assert scheduled == [(channel, _EPG_PROGRAMMES[0])]
    finally:
        dlg.Destroy()


def test_channel_epg_context_menu_is_inert_without_a_callback(host, monkeypatch):
    dlg = ChannelEPGDialog(host, "Sky Mix", _EPG_PROGRAMMES, schedule_callback=None)
    try:
        captured = []
        _capture_menu(monkeypatch, dlg.list_ctrl, captured)
        dlg._show_context_menu()
        assert ("Schedule Recording", False) in captured
    finally:
        dlg.Destroy()


def test_channel_epg_dialog_has_no_buttons(host):
    """Schedule Recording is in the context menu and Escape closes the window,
    so the buttons were only extra Tab stops."""
    dlg = ChannelEPGDialog(host, "Sky Mix", _EPG_PROGRAMMES,
                           schedule_callback=lambda ch, prog: None)
    try:
        panel = [w for w in dlg.GetChildren() if isinstance(w, wx.Panel)][0]
        assert [w for w in panel.GetChildren() if isinstance(w, wx.Button)] == []
    finally:
        dlg.Destroy()


def test_channel_epg_dialog_escape_closes_it(host, monkeypatch):
    dlg = ChannelEPGDialog(host, "Sky Mix", _EPG_PROGRAMMES)
    try:
        ended = []
        monkeypatch.setattr(dlg, "EndModal", lambda code: ended.append(code))
        dlg._on_dialog_key(types.SimpleNamespace(
            GetKeyCode=lambda: wx.WXK_ESCAPE, Skip=lambda *a: None))
        assert ended == [wx.ID_CANCEL]
    finally:
        dlg.Destroy()


def test_channel_epg_dialog_tab_ring_is_two_controls(host):
    dlg = ChannelEPGDialog(host, "Sky Mix", _EPG_PROGRAMMES)
    try:
        for shift in (False, True):
            dlg.description_field.SetFocus()
            dlg._on_description_key(types.SimpleNamespace(
                GetKeyCode=lambda: wx.WXK_TAB, ShiftDown=lambda s=shift: s,
                Skip=lambda *a: None))
            assert dlg.FindFocus() is dlg.list_ctrl
    finally:
        dlg.Destroy()


def test_whats_on_now_enter_on_a_programme_opens_it(host):
    """Enter on a programme has to reach the list.

    A dialog consumes Enter before the focused control ever sees an
    ``EVT_KEY_DOWN``, and this dialog has no default button for wx to press
    instead - the Play button is not one - so pressing Enter on a programme
    did nothing at all. The catch-up list hits the same wall and answers it
    with a char hook.
    """
    dlg = WhatsOnNowDialog(host, _EPG_PROGRAMMES)
    ended = []
    dlg.EndModal = lambda code: ended.append(code)  # type: ignore[assignment]
    try:
        dlg.listbox.Select(0)
        dlg.listbox.GetEventHandler().ProcessEvent(_char_hook(wx.WXK_RETURN))
        assert ended == [wx.ID_OK]
    finally:
        dlg.Destroy()


def test_enter_on_a_hierarchy_only_category_keeps_the_focus_in_the_tree():
    """Expanding a branch is not activating a category.

    The focus was pulled to the channel list, so a screen-reader user
    browsing the categories lost their place.
    """
    focused = []
    client = types.SimpleNamespace(
        group_list=types.SimpleNamespace(
            GetSelection=lambda: wx.NOT_FOUND,
            ToggleSelectedBranch=lambda: focused.append("expanded")),
        channel_list=types.SimpleNamespace(SetFocus=lambda: focused.append("channels")),
        filter_box=types.SimpleNamespace(SetFocus=lambda: focused.append("filter")),
        _activate_selected_group=lambda: focused.append("expanded") or False,
    )
    event = types.SimpleNamespace(GetKeyCode=lambda: wx.WXK_RETURN, ShiftDown=lambda: False)

    appmod.IPTVClient.on_group_key(client, event)

    assert focused == ["expanded"]


def test_the_whats_on_now_dialog_is_destroyed_even_when_the_selection_fails(monkeypatch):
    """A dialog that raised left itself allocated and parent-owned."""
    destroyed = []

    class FakeDialog:
        def __init__(self, *_a, **_k):
            pass

        def ShowModal(self):
            return wx.ID_OK

        def get_selection(self):
            raise RuntimeError("boom")

        def Destroy(self):
            destroyed.append(True)

    monkeypatch.setattr(appmod, "WhatsOnNowDialog", FakeDialog)
    client = types.SimpleNamespace(
        _schedule_epg_program_recording=lambda *_a: None,
        _play_from_whats_on_now=lambda *_a: None,
    )

    with pytest.raises(RuntimeError):
        appmod.IPTVClient._present_whats_on_now(client, [{"title": "x"}], None)

    assert destroyed == [True]


def _report_list_context_event(ctrl, index):
    if wx.Platform == "__WXGTK__":
        event = wx.ListEvent(wx.EVT_LIST_ITEM_RIGHT_CLICK.typeId, ctrl.GetId())
        event.SetIndex(index)
    else:
        rect = ctrl.GetItemRect(index)
        point = rect.GetTopLeft() + wx.Point(5, rect.height // 2)
        event = wx.ContextMenuEvent(wx.EVT_CONTEXT_MENU.typeId, ctrl.GetId(),
                                    ctrl.ClientToScreen(point))
    event.SetEventObject(ctrl)
    return event


def test_a_right_click_acts_on_the_row_under_the_pointer(host):
    """A right-click does not move the selection in a list control.

    The context menu was built from the selected row, so the user pointed at
    one programme and the app took another: the wrong one was played, the
    wrong one was recorded, the wrong one was deleted.
    """
    ctrl = wx.ListCtrl(host, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
    ctrl.InsertColumn(0, "Job")
    for index in range(3):
        ctrl.InsertItem(index, f"Job {index}")
    ctrl.SetSize((250, 180))
    host.Show()
    wx.GetApp().Yield()
    ctrl.Select(0)
    assert appmod._context_row_index(ctrl, _report_list_context_event(ctrl, 2)) == 2
    assert ctrl.GetFirstSelected() == 2


def test_right_click_preserves_selected_group_only_on_a_member(host):
    ctrl = wx.ListCtrl(host, style=wx.LC_REPORT)
    ctrl.InsertColumn(0, "Job")
    for index in range(3):
        ctrl.InsertItem(index, f"Job {index}")
    ctrl.SetSize((250, 180))
    host.Show()
    wx.GetApp().Yield()
    ctrl.Select(0)
    ctrl.Select(1)

    appmod._context_row_index(ctrl, _report_list_context_event(ctrl, 1),
                              keep_multi_selection=True)
    assert ctrl.GetSelectedItemCount() == 2
    assert ctrl.GetFirstSelected() == 0
    assert ctrl.GetNextSelected(0) == 1

    appmod._context_row_index(ctrl, _report_list_context_event(ctrl, 2),
                              keep_multi_selection=True)
    assert ctrl.GetSelectedItemCount() == 1
    assert ctrl.GetFirstSelected() == 2


def test_the_channel_epg_context_menu_uses_the_right_clicked_programme(host, monkeypatch):
    programmes = [
        {"title": "Evening News", "start": "20260907190000", "end": "20260907200000"},
        {"title": "Late Film", "start": "20260907200000", "end": "20260907220000"},
    ]
    dlg = ChannelEPGDialog(host, "Sky Mix", programmes)
    try:
        menus = []
        monkeypatch.setattr(type(dlg.list_ctrl), "PopupMenu",
                            lambda *a, **k: menus.append(True))
        dlg.Show()
        wx.GetApp().Yield()
        ctrl = dlg.list_ctrl
        ctrl.Select(0)

        ctrl.ProcessEvent(_report_list_context_event(ctrl, 1))
        if wx.Platform == "__WXGTK__":
            duplicate = wx.ContextMenuEvent(wx.EVT_CONTEXT_MENU.typeId, ctrl.GetId(),
                                            ctrl.ClientToScreen(wx.Point(10, 60)))
            ctrl.ProcessEvent(duplicate)
        assert ctrl.GetFirstSelected() == 1
        assert menus == [True]

        keyboard = wx.ContextMenuEvent(wx.EVT_CONTEXT_MENU.typeId, ctrl.GetId(), wx.DefaultPosition)
        ctrl.ProcessEvent(keyboard)
        assert ctrl.GetFirstSelected() == 1
        assert menus == [True, True]
    finally:
        dlg.Destroy()


def test_whats_on_now_context_menu_offers_play_and_schedule(host, monkeypatch):
    scheduled = []
    dlg = WhatsOnNowDialog(host, _EPG_PROGRAMMES,
                           schedule_callback=lambda prog: scheduled.append(prog))
    try:
        captured = []
        _capture_menu(monkeypatch, dlg.listbox, captured)
        dlg._show_context_menu()
        assert [label for label, _enabled in captured] == [
            "Play", "Export to Calendar...", "Schedule Recording", "Record Daily", "Record Weekly", "Record Series"]

        dlg.listbox.Select(0)
        dlg._on_schedule(None)
        assert scheduled == [_EPG_PROGRAMMES[0]]
    finally:
        dlg.Destroy()


# --------------------------------------------------------------------------- #
# The source managers open on the list, not on the first button
# --------------------------------------------------------------------------- #
def test_source_managers_focus_their_list_on_open(host, monkeypatch):
    focused = []
    monkeypatch.setattr(SourceNamesMixin, "_focus_source_list",
                        lambda self: focused.append(type(self).__name__))

    dlg = PlaylistManagerDialog(host, ["http://example.invalid/a.m3u"])
    dlg.Destroy()
    dlg = EPGManagerDialog(host, ["http://example.invalid/epg.xml"])
    dlg.Destroy()

    assert focused == ["PlaylistManagerDialog", "EPGManagerDialog"]


def test_focus_source_list_selects_the_first_row(wx_app):
    calls = []
    listbox = types.SimpleNamespace(
        GetCount=lambda: 3,
        GetSelection=lambda: wx.NOT_FOUND,
        SetSelection=lambda index: calls.append(("select", index)),
        SetFocus=lambda: calls.append(("focus", None)),
    )
    holder = types.SimpleNamespace(lb=listbox)
    SourceNamesMixin._focus_source_list(holder)
    # The immediate pass focuses; the CallAfter pass runs on the next idle.
    assert ("focus", None) in calls


# --------------------------------------------------------------------------- #
# The stream-URL field is optional
# --------------------------------------------------------------------------- #
def test_stream_url_field_can_be_hidden(host):
    ctrl = wx.TextCtrl(host, style=wx.TE_READONLY | wx.TE_MULTILINE)
    client = types.SimpleNamespace(url_display=ctrl, show_channel_url=False)
    IPTVClient._apply_channel_url_visibility(client)
    assert not ctrl.IsShown()

    client.show_channel_url = True
    IPTVClient._apply_channel_url_visibility(client)
    assert ctrl.IsShown()


def _tab_ring_client(show_channel_url, focus, navigations):
    return types.SimpleNamespace(
        show_channel_url=show_channel_url,
        channel_list=types.SimpleNamespace(
            SetFocus=lambda: focus.append("channels"),
            Navigate=lambda flags: navigations.append(flags)),
        episode_description_field=types.SimpleNamespace(
            SetFocus=lambda: focus.append("description"),
            Navigate=lambda flags: navigations.append(flags)),
        url_display=types.SimpleNamespace(
            SetFocus=lambda: focus.append("url"),
            Navigate=lambda flags: navigations.append(flags)),
        filter_box=types.SimpleNamespace(SetFocus=lambda: focus.append("search")),
        play_selected=lambda *a, **kw: None,
        _navigate_forward=IPTVClient._navigate_forward,
    )


def _tab_event(shift=False):
    return types.SimpleNamespace(
        GetKeyCode=lambda: wx.WXK_TAB,
        ShiftDown=lambda: shift,
        HasAnyModifiers=lambda: shift,
        Skip=lambda *a: None,
    )


def test_tab_from_the_channel_list_reaches_the_episode_description():
    """The description is the next stop whether or not the URL field is on."""
    for show_url in (False, True):
        focus, navigations = [], []
        client = _tab_ring_client(show_url, focus, navigations)
        IPTVClient.on_channel_key(client, _tab_event())
        assert focus == ["description"]
        assert navigations == []


def test_shift_tab_from_the_episode_description_returns_to_the_channel_list():
    """The reported bug: with the URL field off Shift+Tab went nowhere.

    It focused the hidden stream-URL control, and SetFocus on a hidden window
    does nothing, so the user was stranded in the description field.
    """
    for show_url in (False, True):
        focus, navigations = [], []
        client = _tab_ring_client(show_url, focus, navigations)
        IPTVClient._on_episode_description_key(client, _tab_event(shift=True))
        assert focus == ["channels"]
        assert navigations == []


def test_tab_from_the_episode_description_reaches_the_url_field_when_shown():
    focus, navigations = [], []
    client = _tab_ring_client(True, focus, navigations)
    IPTVClient._on_episode_description_key(client, _tab_event())
    assert focus == ["url"]
    assert navigations == []


def test_hidden_stream_url_field_lets_tab_wrap_by_normal_traversal():
    """Tab out of the last control must be undoable with Shift+Tab.

    Shift+Tab from the search box goes to the categories tree, so sending Tab
    there put the user two controls away from the channel they left. With the
    URL field hidden the episode description is simply the last control: hand
    Tab to normal traversal, whose wrap to the playlist-scope combo is exactly
    what Shift+Tab from that combo reverses -- verified against NVDA, which
    announces the original row ("list item 2 of 5") on the way back.
    """
    focus, navigations = [], []
    client = _tab_ring_client(False, focus, navigations)
    IPTVClient._on_episode_description_key(client, _tab_event())
    assert focus == []
    assert navigations == [
        wx.NavigationKeyEvent.IsForward | wx.NavigationKeyEvent.FromTab]

    focus.clear()
    navigations.clear()
    client.show_channel_url = True
    IPTVClient._on_url_display_key(client, _tab_event())
    assert focus == []
    assert navigations == [
        wx.NavigationKeyEvent.IsForward | wx.NavigationKeyEvent.FromTab]


def test_shift_tab_from_channel_list_still_goes_to_search():
    focus = []
    client = types.SimpleNamespace(
        show_channel_url=False,
        filter_box=types.SimpleNamespace(SetFocus=lambda: focus.append("search")),
        play_selected=lambda *a, **kw: None,
    )
    event = types.SimpleNamespace(
        GetKeyCode=lambda: wx.WXK_TAB,
        ShiftDown=lambda: True,
        Skip=lambda *a: None,
    )
    IPTVClient.on_channel_key(client, event)
    assert focus == ["search"]


# --------------------------------------------------------------------------- #
# Record from the built-in player
# --------------------------------------------------------------------------- #
def _player_client(**overrides):
    recorded = []
    client = types.SimpleNamespace(
        _internal_player_channel={"name": "Sky Mix"},
        _internal_player_stream_kind="live",
        _record_channel=lambda channel: recorded.append(channel),
        _sync_internal_player_record_state=lambda: recorded.append("sync"),
    )
    for key, value in overrides.items():
        setattr(client, key, value)
    return client, recorded


def test_player_record_button_records_the_playing_channel(monkeypatch):
    monkeypatch.setattr(appmod.wx, "MessageBox", lambda *a, **kw: wx.OK)
    client, recorded = _player_client()
    IPTVClient._record_from_internal_player(client)
    assert recorded == [{"name": "Sky Mix"}, "sync"]


def test_player_record_button_needs_something_playing(monkeypatch):
    shown = []
    monkeypatch.setattr(appmod.wx, "MessageBox", lambda *a, **kw: shown.append(a) or wx.OK)
    client, recorded = _player_client(_internal_player_channel=None)
    IPTVClient._record_from_internal_player(client)
    assert recorded == []
    assert len(shown) == 1


def test_player_record_button_refuses_catch_up(monkeypatch):
    shown = []
    monkeypatch.setattr(appmod.wx, "MessageBox", lambda *a, **kw: shown.append(a) or wx.OK)
    client, recorded = _player_client(_internal_player_stream_kind="catchup")
    IPTVClient._record_from_internal_player(client)
    assert recorded == []
    assert "catch-up" in shown[0][0]


def test_player_record_state_follows_the_recorder():
    states = []
    frame = types.SimpleNamespace(set_recording_state=lambda active: states.append(active))
    client = types.SimpleNamespace(
        _internal_player_frame=frame,
        _internal_player_channel={"name": "Sky Mix"},
        _channel_record_key=lambda _channel: "sky",
        recorder=types.SimpleNamespace(is_recording=lambda key: key == "sky"),
    )
    IPTVClient._sync_internal_player_record_state(client)
    assert states == [True]

    client.recorder = types.SimpleNamespace(is_recording=lambda _key: False)
    IPTVClient._sync_internal_player_record_state(client)
    assert states == [True, False]


def test_player_record_state_is_a_no_op_without_a_player():
    client = types.SimpleNamespace(_internal_player_frame=None)
    IPTVClient._sync_internal_player_record_state(client)  # must not raise


# --------------------------------------------------------------------------- #
# The update flow asks once and then gets on with it
# --------------------------------------------------------------------------- #
def _update_client(**overrides):
    """An IPTVClient stand-in carrying only the update-flow state."""
    client = types.SimpleNamespace(
        _update_progress_dlg=None,
        _update_in_progress=True,
        _update_install_pending=False,
        closed=[],
        boxes=[],
        Close=lambda: client.closed.append(True),
    )
    for key, value in overrides.items():
        setattr(client, key, value)
    return client


def test_install_handoff_reuses_the_progress_dialog_instead_of_a_new_box(monkeypatch):
    """No click stands between the download finishing and the install starting.

    The old flow put a modal "the update is installing" box here, which had to
    be read and dismissed inside the 30 seconds update_helper.ps1 waits before
    it kills this process. The notice now arrives in a fresh progress dialog -
    no button to press - because NVDA reads a progress dialog's text when it
    appears, and says nothing when the text of an open one changes.
    """
    events = []

    class _Progress:
        def __init__(self, title, message, **kwargs):
            events.append(("open", message, kwargs.get("style", 0)))

        def Pulse(self, msg=""):
            events.append(("pulse", msg))

    old = types.SimpleNamespace(Pulse=lambda msg="": events.append(("old-pulse", msg)),
                                Destroy=lambda: events.append(("destroy-old",)))
    monkeypatch.setattr(appmod.wx, "ProgressDialog", _Progress)
    client = _update_client(_update_progress_dlg=old)
    client._fresh_update_message = appmod.IPTVClient._fresh_update_message.__get__(client)
    appmod.IPTVClient._show_update_installing_progress(client)
    opened = [event for event in events if event[0] == "open"]
    assert len(opened) == 1
    # It still says the app will come back by itself, and that opening it by
    # hand mid-install fails - just without demanding a keypress to say so.
    assert "close and start again by itself" in opened[0][1]
    assert "do not open it yourself" in opened[0][1]
    assert not opened[0][2] & appmod.wx.PD_CAN_ABORT
    assert ("destroy-old",) in events
    assert isinstance(client._update_progress_dlg, _Progress)
    assert not hasattr(appmod.IPTVClient, "_warn_update_is_installing")
    # Every later poll only keeps the dialog alive: no second dialog, and no
    # re-sent text to cut NVDA off and start it from the top.
    events.clear()
    appmod.IPTVClient._show_update_installing_progress(client)
    assert events == [("pulse", "")]


def test_install_handoff_survives_a_missing_progress_dialog():
    client = _update_client(_update_progress_dlg=None)
    appmod.IPTVClient._show_update_installing_progress(client)  # must not raise


def test_close_for_update_install_lingers_before_quitting(monkeypatch):
    """The message needs to be on screen long enough for NVDA to speak it,
    and the app still has to quit well inside the helper's 30s window."""
    scheduled = []
    monkeypatch.setattr(
        appmod.wx, "CallLater",
        lambda ms, fn: scheduled.append((ms, fn)))
    handoffs = []
    client = _update_client(_finish_update_handoff=lambda: handoffs.append(True))
    appmod.IPTVClient._close_for_update_install(client)

    assert len(scheduled) == 1
    delay, callback = scheduled[0]
    assert delay == appmod._UPDATE_HANDOFF_LINGER_MS
    assert 0 < delay < 30_000, "must quit before update_helper.ps1 kills us"
    assert not client.closed, "closing before the linger would hide the message"

    callback()
    assert handoffs == [True]


def test_finish_update_handoff_keeps_the_gate_shut_then_closes():
    destroyed = []
    client = _update_client(
        _destroy_update_progress=lambda **kw: destroyed.append(kw))
    appmod.IPTVClient._finish_update_handoff(client)
    # end_flow=False: the update carries on in the helper after we are gone, so
    # a queued prompt must not be able to start a second one.
    assert destroyed == [{"end_flow": False}]
    assert client.closed == [True]


def test_finished_update_is_silent_on_success_and_loud_on_failure(monkeypatch, tmp_path):
    boxes = []
    monkeypatch.setattr(appmod, "message_box",
                        lambda *a, **kw: boxes.append(a[1] if len(a) > 1 else ""))
    monkeypatch.setattr(appmod, "get_user_config_dir", lambda create=False: str(tmp_path))

    pending = {"version": appmod.app_meta.APP_VERSION}
    monkeypatch.setattr(appmod.updater, "read_update_pending", lambda _d: dict(pending))
    monkeypatch.setattr(appmod.updater, "clear_update_pending", lambda _d: None)

    # Came back on the version we were aiming for: one confirmation, then the
    # pending marker is consumed either way.
    appmod.IPTVClient._report_finished_update(types.SimpleNamespace())
    assert boxes == ["Update Complete"]

    # Came back on the old version: the install did not land, so say so.
    pending["version"] = "9999.0.0"
    appmod.IPTVClient._report_finished_update(types.SimpleNamespace())
    assert boxes == ["Update Complete", "Update Not Completed"]


def test_update_success_confirmation_names_the_new_version(monkeypatch, tmp_path):
    """Issue #19: after a restart the user must hear that the update landed."""
    bodies = []
    monkeypatch.setattr(appmod, "message_box", lambda *a, **kw: bodies.append(a))
    monkeypatch.setattr(appmod, "get_user_config_dir", lambda create=False: str(tmp_path))
    monkeypatch.setattr(appmod.updater, "read_update_pending",
                        lambda _d: {"version": appmod.app_meta.APP_VERSION})
    monkeypatch.setattr(appmod.updater, "clear_update_pending", lambda _d: None)

    appmod.IPTVClient._report_finished_update(types.SimpleNamespace())

    assert len(bodies) == 1
    message, title, style = bodies[0]
    assert title == "Update Complete"
    assert appmod.app_meta.APP_VERSION in message
    assert appmod.app_meta.APP_DISPLAY_NAME in message
    assert style == appmod.wx.OK | appmod.wx.ICON_INFORMATION


def test_update_report_only_runs_when_a_pending_marker_exists(monkeypatch, tmp_path):
    """A plain start (or a check that found nothing new) must show nothing."""
    boxes = []
    monkeypatch.setattr(appmod, "message_box", lambda *a, **kw: boxes.append(a))
    monkeypatch.setattr(appmod, "get_user_config_dir", lambda create=False: str(tmp_path))
    monkeypatch.setattr(appmod.updater, "read_update_pending", lambda _d: None)

    appmod.IPTVClient._report_finished_update(types.SimpleNamespace())
    assert boxes == []



# --------------------------------------------------------------------------- #
# The catch-up dialog has no buttons at all
# --------------------------------------------------------------------------- #
def test_catchup_dialog_has_no_close_button(host):
    """Close was a Tab stop that only did what Escape already does."""
    dlg = CatchupDialog(host, "BBC One", [
        {"start": "20260101120000", "end": "20260101130000",
         "title": "News", "description": "The one o'clock news."},
    ])
    try:
        buttons = [w for w in dlg.GetChildren()[0].GetChildren()
                   if isinstance(w, wx.Button)]
        assert buttons == []
    finally:
        dlg.Destroy()


def test_catchup_dialog_tab_ring_is_two_controls(host):
    dlg = CatchupDialog(host, "BBC One", [
        {"start": "20260101120000", "end": "20260101130000", "title": "News"},
    ])
    try:
        tab = types.SimpleNamespace(
            GetKeyCode=lambda: wx.WXK_TAB,
            ShiftDown=lambda: False,
            HasAnyModifiers=lambda: False,
            Skip=lambda *a: None,
        )
        dlg._on_key(tab)
        assert dlg.FindFocus() is dlg.description_field
        dlg._on_description_key(tab)
        assert dlg.FindFocus() is dlg.listbox

        shift_tab = types.SimpleNamespace(
            GetKeyCode=lambda: wx.WXK_TAB,
            ShiftDown=lambda: True,
            HasAnyModifiers=lambda: True,
            Skip=lambda *a: None,
        )
        dlg.description_field.SetFocus()
        dlg._on_description_key(shift_tab)
        assert dlg.FindFocus() is dlg.listbox
    finally:
        dlg.Destroy()


def test_catchup_dialog_escape_still_closes_it(host, monkeypatch):
    dlg = CatchupDialog(host, "BBC One", [])
    try:
        ended = []
        monkeypatch.setattr(dlg, "EndModal", lambda code: ended.append(code))
        skipped = []
        dlg._on_dialog_key(types.SimpleNamespace(
            GetKeyCode=lambda: wx.WXK_ESCAPE,
            Skip=lambda *a: skipped.append(True)))
        assert ended == [wx.ID_CANCEL]
        assert skipped == []
    finally:
        dlg.Destroy()


# --------------------------------------------------------------------------- #
# The update hand-off waits for the helper's own window
# --------------------------------------------------------------------------- #
def test_update_handoff_waits_for_the_helper_window(monkeypatch, tmp_path):
    """Closing on a timer left the screen empty while PowerShell started up."""
    ready = tmp_path / "update_window_ready"
    later = []
    monkeypatch.setattr(appmod.wx, "CallLater",
                        lambda ms, fn, *a: later.append((ms, fn)))
    pulses = []
    client = types.SimpleNamespace(
        _show_update_installing_progress=lambda: pulses.append(True),
        _finish_update_handoff=lambda: None,
    )

    IPTVClient._close_for_update_install(client, str(ready))
    # Nothing scheduled to close yet: the helper has not reported in.
    assert later and later[-1][0] == appmod._UPDATE_HANDOFF_POLL_MS
    assert pulses == [True]

    ready.write_text("", encoding="utf-8")
    later[-1][1]()
    assert later[-1][0] == appmod._UPDATE_HANDOFF_LINGER_MS
    assert later[-1][1] == client._finish_update_handoff


def test_update_handoff_gives_up_on_a_helper_that_never_reports(monkeypatch, tmp_path):
    later = []
    monkeypatch.setattr(appmod.wx, "CallLater",
                        lambda ms, fn, *a: later.append((ms, fn)))
    clock = [0.0]
    monkeypatch.setattr(appmod.time, "monotonic", lambda: clock[0])
    client = types.SimpleNamespace(
        _show_update_installing_progress=lambda: None,
        _finish_update_handoff=lambda: None,
    )

    IPTVClient._close_for_update_install(client, str(tmp_path / "never"))
    assert later[-1][0] == appmod._UPDATE_HANDOFF_POLL_MS
    clock[0] = appmod._UPDATE_HANDOFF_MAX_WAIT_SECONDS + 1
    later[-1][1]()
    assert later[-1][0] == appmod._UPDATE_HANDOFF_LINGER_MS


def test_the_app_never_presses_alt_to_take_the_foreground():
    """Alt is what opens a menu bar.

    Synthesising an Alt keypress is the well-known trick for unlocking
    SetForegroundWindow, and it left the user in the menu bar instead of the
    channel list after every restore from the tray, every time a second copy
    brought the running one to the front, and at the end of every update.
    """
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    foreground = source[source.index("def _force_foreground"):
                        source.index("def _restore_focus_after_tray")]
    assert "keybd_event" not in foreground
    assert "VK_MENU" not in foreground
    # The part that really grants the right is still there.
    assert "AttachThreadInput" in foreground
    assert "SetForegroundWindow" in foreground
    assert "keybd_event" not in source, "no other path may press keys either"


# --------------------------------------------------------------------------- #
# The recording problem-times dialog
# --------------------------------------------------------------------------- #
def test_recording_problem_times_dialog_lists_jumps(host):
    problems = [
        {"message": "Cannot use 4:2:2", "level": "error", "count": 2,
         "clock_times": ["0:00:10", "0:00:40"], "media_times": []},
        {"message": "Will reconnect at 100", "level": "warning", "count": 1,
         "clock_times": ["0:01:30"], "media_times": ["0:01:25"]},
    ]
    dlg = appmod.RecordingProblemTimesDialog(
        host, title="Komisarz Alex", problems=problems)
    try:
        rows = dlg.list_box.GetStrings()
        assert len(rows) == 2
        assert "0:00:10" in rows[0] and "0:00:40" in rows[0]
        assert "Cannot use 4:2:2" in rows[0]
        assert "0:01:30" in rows[1]
        assert dlg.list_box.HasFocus() or dlg.list_box.FindFocus() is dlg.list_box
        assert dlg.copy_btn is not None
    finally:
        dlg.Destroy()


def test_recording_problem_times_dialog_without_any_times(host):
    dlg = appmod.RecordingProblemTimesDialog(
        host, title="Show", problems=[])
    try:
        rows = dlg.list_box.GetStrings()
        assert rows == [appmod._(
            "No timed problems were found in the newest recording log.")]
    finally:
        dlg.Destroy()


# --------------------------------------------------------------------------- #
# Issue #28: the What's New dialog hides older English releases behind a toggle
# --------------------------------------------------------------------------- #
def test_changelog_dialog_hides_older_releases_behind_a_toggle(host):
    dlg = appmod.ChangelogDialog(host)
    try:
        # The bundled history is far longer than the three-release window.
        assert dlg.toggle_btn is not None
        initial = dlg.text.GetValue()
        assert f"## v{appmod.app_meta.APP_VERSION}" in initial
        assert "## v1.138.3" not in initial
        assert dlg.toggle_btn.GetLabel() == "Show older releases (English)"

        dlg._on_toggle_older(None)
        expanded = dlg.text.GetValue()
        assert "Older releases (English)" in expanded
        assert "## v1.138.3" in expanded
        assert dlg.toggle_btn.GetLabel() == "Hide older releases"

        dlg._on_toggle_older(None)
        assert dlg.text.GetValue() == initial
        assert dlg.toggle_btn.GetLabel() == "Show older releases (English)"
    finally:
        dlg.Destroy()


# --------------------------------------------------------------------------- #
# Issue #3: What's on Now keyboard behaviour
# --------------------------------------------------------------------------- #
_ACCENTED_PROGRAMMES = [
    {"title": "Événement spécial", "start": "20260907190000", "end": "20260907200000",
     "description": "", "channel_name": "Sky Mix"},
    {"title": "Evening News", "start": "20260907200000", "end": "20260907210000",
     "description": "", "channel_name": "Sky Mix"},
]


def _whats_on_key(key_code, shift=False, uni_key=0):
    calls = []
    return types.SimpleNamespace(
        GetKeyCode=lambda: key_code,
        GetUnicodeKey=lambda: uni_key,
        ShiftDown=lambda: shift,
        Skip=lambda *args: calls.append("skip"),
        skipped=calls,
    )


def test_whats_on_now_plain_tab_moves_to_the_filter_box(host):
    dlg = WhatsOnNowDialog(host, _EPG_PROGRAMMES)
    try:
        dlg.listbox.SetFocus()
        dlg._on_key_down(_whats_on_key(wx.WXK_TAB))
        assert dlg.FindFocus() is dlg.search_box
    finally:
        dlg.Destroy()


def test_whats_on_now_shift_tab_keeps_normal_traversal(host):
    dlg = WhatsOnNowDialog(host, _EPG_PROGRAMMES)
    try:
        dlg.listbox.SetFocus()
        event = _whats_on_key(wx.WXK_TAB, shift=True)
        dlg._on_key_down(event)
        # Shift+Tab is left for wx's own traversal instead of jumping to the
        # filter box, and focus never leaves the list.
        assert event.skipped == ["skip"]
        assert dlg.FindFocus() is dlg.listbox
    finally:
        dlg.Destroy()


def test_whats_on_now_type_ahead_matches_accented_letters(host):
    dlg = WhatsOnNowDialog(host, _ACCENTED_PROGRAMMES)
    try:
        dlg._on_key_down(_whats_on_key(0, uni_key=ord("é")))
        assert dlg._type_ahead_buffer == "é"
        assert dlg.listbox.GetFirstSelected() == 0
    finally:
        dlg.Destroy()


def test_whats_on_now_type_ahead_still_matches_plain_ascii(host):
    dlg = WhatsOnNowDialog(host, _ACCENTED_PROGRAMMES)
    try:
        dlg._on_key_down(_whats_on_key(ord("e"), uni_key=ord("e")))
        assert dlg._type_ahead_buffer == "e"
        # "Evening News", not the accented "Événement spécial".
        assert dlg.listbox.GetFirstSelected() == 1
    finally:
        dlg.Destroy()


# --------------------------------------------------------------------------- #
# Issue #3: the source managers' lists need accessible names
# --------------------------------------------------------------------------- #
def test_source_manager_lists_carry_accessible_names(host):
    dlg = PlaylistManagerDialog(host, ["http://example.invalid/a.m3u"])
    try:
        assert dlg.lb.GetName() == "Configured playlists and providers"
    finally:
        dlg.Destroy()
    dlg = EPGManagerDialog(host, ["http://example.invalid/epg.xml"])
    try:
        assert dlg.lb.GetName() == "Configured EPG sources"
    finally:
        dlg.Destroy()


# --------------------------------------------------------------------------- #
# Issue #3: the channel EPG dialog starts on the programme airing now
# --------------------------------------------------------------------------- #
def test_a_failed_recording_is_reported_to_the_user():
    """A recording that never started has to reach the user.

    The job record keeps the reason, but nothing showed it: the dialog lists
    the status, and the recording simply never appeared.
    """
    import main as appmod
    import dvr

    shown = []

    class FakeScheduler:
        def list_jobs(self, include_done=True):
            return [{"id": "job1", "status": dvr.STATUS_FAILED, "title": "News",
                     "message": "Could not find a stream URL for this channel."}]

    client = appmod.IPTVClient.__new__(appmod.IPTVClient)
    client.dvr_scheduler = FakeScheduler()
    client._show_or_queue_message_box = lambda *args, **kwargs: shown.append(args)

    appmod.IPTVClient._report_failed_recordings(client)

    assert len(shown) == 1
    assert "News" in shown[0][0]
    assert "Could not find a stream URL" in shown[0][0]

    # The same job is not reported twice.
    appmod.IPTVClient._report_failed_recordings(client)
    assert len(shown) == 1


def test_a_missed_recording_is_reported_to_the_user():
    import main as appmod
    import dvr

    shown = []

    class FakeScheduler:
        def list_jobs(self, include_done=True):
            return [{"id": "job2", "status": dvr.STATUS_MISSED, "title": "Sport"}]

    client = appmod.IPTVClient.__new__(appmod.IPTVClient)
    client.dvr_scheduler = FakeScheduler()
    client._show_or_queue_message_box = lambda *args, **kwargs: shown.append(args)

    appmod.IPTVClient._report_failed_recordings(client)

    assert len(shown) == 1
    assert "Sport" in shown[0][0]


def test_the_scheduled_recordings_dialog_keeps_the_row_the_user_was_on(host):
    """The dialog is refreshed on every scheduler change.

    It used to select row 0 and take the focus every time, so a screen-reader
    user browsing the schedule lost their place whenever a recording started
    or finished.
    """
    import main as appmod

    class Host(wx.Frame):
        def _schedule_window_label(self, job):
            return str(job.get("title") or "")

        def _recording_format_label(self, fmt):
            return str(fmt or "")

    class FakeScheduler:
        def list_jobs(self, include_done=True):
            return [{"id": "a", "title": "First", "status": "scheduled"},
                    {"id": "b", "title": "Second", "status": "scheduled"}]

    window = Host(None, title="dvr host")
    dlg = appmod.ScheduledRecordingsDialog(window, FakeScheduler())
    try:
        dlg.refresh()
        # The list allows multi-selection, so the user clears the first row and
        # moves to the second one.
        dlg.list_ctrl.SetItemState(0, 0, wx.LIST_STATE_SELECTED)
        dlg.list_ctrl.Select(1)
        assert dlg.list_ctrl.GetFirstSelected() == 1
        dlg.refresh()
        assert dlg.list_ctrl.GetFirstSelected() == 1
    finally:
        dlg.Destroy()
        window.Destroy()


def test_a_forced_now_playing_refresh_ignores_the_throttle(monkeypatch):
    """The EPG import refreshes the row labels right after it finishes.

    The 30 s throttle used to swallow that refresh, so the app said the guide
    was up to date while the rows still showed the programme from before the
    import.
    """
    import main as appmod

    calls = []

    class FakeDatabase:
        def __init__(self, *_args, **_kwargs):
            pass

        def get_all_now_next(self):
            return []

        def get_channel_ids_lower(self):
            return set()

        def close(self):
            pass

    monkeypatch.setattr(appmod, "EPGDatabase", FakeDatabase)
    client = appmod.IPTVClient.__new__(appmod.IPTVClient)
    client.config = {"epg_enabled": True}
    client._now_playing_refreshed_at = time.time()
    client._build_now_playing_labels = (
        lambda channels, known_ids=None, playlist_channels=None: calls.append(channels) or {})
    client._build_now_playing_descriptions = (
        lambda channels, known_ids=None, playlist_channels=None: {})
    client._now_playing_lock = __import__("threading").RLock()
    client._now_playing_labels = {}
    client._now_playing_descriptions = {}

    client._refresh_now_playing_labels()
    assert calls == [], "the throttle swallowed a normal refresh"

    client._refresh_now_playing_labels(force=True)
    assert calls == [[]], "a forced refresh did not run"


def test_now_playing_refresh_reuses_guide_indexes_for_labels_and_descriptions(monkeypatch):
    import main as appmod

    class FakeDatabase:
        def __init__(self, *_args, **_kwargs):
            pass

        def get_all_now_next(self):
            return {}

        def get_channel_ids_lower(self):
            return set()

        def close(self):
            pass

    monkeypatch.setattr(appmod, "EPGDatabase", FakeDatabase)
    client = appmod.IPTVClient.__new__(appmod.IPTVClient)
    client.config = {"epg_enabled": True}
    client.all_channels = []
    client._playlist_load_token = 0
    client._now_playing_refreshed_at = 0
    client._now_playing_lock = __import__("threading").RLock()
    client._now_playing_labels = {}
    client._now_playing_descriptions = {}
    seen = []
    client._build_now_playing_labels = (
        lambda *args, **kwargs: seen.append(kwargs["indexes"]) or {})
    client._build_now_playing_descriptions = (
        lambda *args, **kwargs: seen.append(kwargs["indexes"]) or {})
    monkeypatch.setattr(appmod.wx, "CallAfter", lambda callback, *args: callback(*args))

    client._refresh_now_playing_labels(force=True)

    assert len(seen) == 2
    assert seen[0] is seen[1]


def test_now_playing_refresh_defers_while_user_interacts(monkeypatch):
    import main as appmod
    from responsiveness import WorkGate

    class FakeClock:
        def __init__(self):
            self.now = 1000.0

        def __call__(self):
            return self.now

    queried = []

    class FakeDatabase:
        def __init__(self, *_args, **_kwargs):
            queried.append(True)

        def get_all_now_next(self):
            return {}

        def get_channel_ids_lower(self):
            return set()

        def close(self):
            pass

    monkeypatch.setattr(appmod, "EPGDatabase", FakeDatabase)
    client = appmod.IPTVClient.__new__(appmod.IPTVClient)
    client.config = {"epg_enabled": True}
    client.all_channels = []
    client._playlist_load_token = 0
    client._now_playing_refreshed_at = 0
    client._now_playing_lock = __import__("threading").RLock()
    client._now_playing_labels = {}
    client._now_playing_descriptions = {}
    gate = WorkGate(clock=FakeClock())
    client._work_gate = gate
    retries = []
    client._retry_now_playing_later = lambda force: retries.append(force)

    gate.note_interaction()
    client._refresh_now_playing_labels(force=True)

    assert queried == [], "the refresh queried the guide while the user was interacting"
    assert retries == [True], "the deferred refresh was not rescheduled"
    assert client._now_playing_refreshed_at == 0, "deferral must not consume the throttle slot"


def test_stale_now_playing_refresh_does_not_replace_new_playlist_labels(monkeypatch):
    import main as appmod

    started = threading.Event()
    release = threading.Event()

    class FakeDatabase:
        def __init__(self, *_args, **_kwargs):
            pass

        def get_all_now_next(self):
            return []

        def get_channel_ids_lower(self):
            return set()

        def close(self):
            pass

    monkeypatch.setattr(appmod, "EPGDatabase", FakeDatabase)
    client = appmod.IPTVClient.__new__(appmod.IPTVClient)
    old_channels = [{"name": "Old"}]
    client.all_channels = old_channels
    client._playlist_load_token = 1
    client.config = {"epg_enabled": True}
    client._now_playing_refreshed_at = 0
    client._now_playing_lock = threading.RLock()
    client._now_playing_labels = {"old": "keep"}
    client._now_playing_descriptions = {}

    def delayed_labels(*_args, **_kwargs):
        started.set()
        release.wait(5)
        return {"old": "stale"}

    client._build_now_playing_labels = delayed_labels
    client._build_now_playing_descriptions = lambda *args, **kwargs: {}
    worker = threading.Thread(target=client._refresh_now_playing_labels)
    worker.start()
    assert started.wait(5)

    # A newer refresh supersedes the in-flight one at the gate (#109),
    # and the playlist is replaced too: either guard drops the result.
    client._work_gate.begin("now_playing")
    client.all_channels = [{"name": "New"}]
    client._playlist_load_token = 2
    release.set()
    worker.join(5)
    assert not worker.is_alive()
    assert client._now_playing_labels == {"old": "keep"}


def test_channel_epg_dialog_selects_the_programme_airing_now(host):
    import datetime

    now = datetime.datetime.now(datetime.timezone.utc)

    def stamp(moment):
        return moment.strftime("%Y%m%d%H%M%S")

    programmes = [
        {"title": "Earlier", "start": stamp(now - datetime.timedelta(hours=3)),
         "end": stamp(now - datetime.timedelta(hours=2)), "description": ""},
        {"title": "On Now", "start": stamp(now - datetime.timedelta(minutes=30)),
         "end": stamp(now + datetime.timedelta(minutes=30)), "description": ""},
        {"title": "Later", "start": stamp(now + datetime.timedelta(hours=2)),
         "end": stamp(now + datetime.timedelta(hours=3)), "description": ""},
    ]
    dlg = ChannelEPGDialog(host, "Sky Mix", programmes)
    try:
        assert dlg.list_ctrl.GetItemCount() == 3
        assert dlg.list_ctrl.IsSelected(1)
        assert dlg.list_ctrl.GetFocusedItem() == 1
    finally:
        dlg.Destroy()


def test_cast_device_list_has_accessible_name(host, monkeypatch):
    monkeypatch.setattr(CastDiscoveryDialog, "_start_discovery", lambda _self: None)
    dlg = CastDiscoveryDialog(host, types.SimpleNamespace())
    try:
        assert dlg.listbox.GetName() == "Select Device to Cast"
        assert dlg.devices_label.GetLabel() == "Select Device to Cast"
        if wx.Platform == "__WXMSW__":
            assert dlg.devices_label.GetId() == dlg.listbox.GetId() - 1
    finally:
        dlg.Destroy()
