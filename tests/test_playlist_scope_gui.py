"""Scope activation and traversal through real main-window wx controls."""

import pytest
import wx
from unittest.mock import patch

import main
from client_m3u import M3uCacheMixin
from tools.playlist_benchmark import build_playlist_text, group_channels
from tools.smoke_favorites_shutdown import CONFIG


def _key(control, code, *, shift=False):
    event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    event.SetKeyCode(code)
    event.SetShiftDown(shift)
    control.GetEventHandler().ProcessEvent(event)
    return event


@pytest.fixture
def scope_frame(monkeypatch):
    app = wx.GetApp() or wx.App()
    saves = []
    config = {**CONFIG, "playlist_scope": "p1"}
    monkeypatch.setattr(main, "load_config", lambda: config.copy())
    monkeypatch.setattr(main, "save_config", lambda value: saves.append(value["playlist_scope"]))
    monkeypatch.setattr(main.IPTVClient, "_run_deferred_startup_tasks", lambda self: None)
    frame = main.IPTVClient()
    frame.Show()
    app.Yield()
    frame.playlist_sources = [{"id": "p1", "name": "One"}, {"id": "p2", "name": "Two"}]
    frame.all_channels = [
        {"name": "One", "group": "First", "playlist-id": "p1"},
        {"name": "Two", "group": "Second", "playlist-id": "p2"},
    ]
    frame.channels_by_group = {"First": frame.all_channels[:1], "Second": frame.all_channels[1:]}
    frame._fill_playlist_scope_combo()
    frame._refresh_group_ui()
    frame.playlist_scope_combo.SetFocus()
    app.Yield()
    yield frame, saves, app
    frame._exit_forced = True
    frame.Destroy()
    app.Yield()


def test_enter_commits_once_and_keeps_combo_focus(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo
    combo.SetSelection(2)

    _key(combo, wx.WXK_RETURN)
    _key(combo, wx.WXK_RETURN)
    app.Yield()

    assert frame.playlist_scope == "p2"
    assert saves == ["p2"]
    assert wx.Window.FindFocus() is combo
    assert frame._group_keys == ["All Channels", "Second"]
    assert frame.channel_list.GetCount() == 1


def test_enter_empty_playlist_keeps_combo_focus(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo
    frame.all_channels = frame.all_channels[:1]
    frame.channels_by_group = {"First": frame.all_channels}
    combo.SetSelection(2)

    _key(combo, wx.WXK_RETURN)
    app.Yield()

    assert frame.playlist_scope == "p2"
    assert saves == ["p2"]
    assert frame.channel_list.GetCount() == 0
    assert wx.Window.FindFocus() is combo


def test_mouse_choice_commits_once_and_keeps_combo_focus(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo
    combo.SetSelection(2)
    combo.SetFocus()
    combo.GetEventHandler().ProcessEvent(wx.MouseEvent(wx.wxEVT_LEFT_DOWN))
    choice = wx.CommandEvent(wx.wxEVT_CHOICE, combo.GetId())
    combo.GetEventHandler().ProcessEvent(choice)
    combo.GetEventHandler().ProcessEvent(choice)
    app.Yield()

    assert frame.playlist_scope == "p2"
    assert saves == ["p2"]
    assert wx.Window.FindFocus() is combo


def test_mouse_open_without_choice_does_not_arm_later_keyboard_preview(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo

    # Opening and closing the native picker on its current item need not
    # produce EVT_CHOICE. A later keyboard choice may arrive before its hook.
    combo.GetEventHandler().ProcessEvent(wx.MouseEvent(wx.wxEVT_LEFT_DOWN))
    combo.GetEventHandler().ProcessEvent(wx.MouseEvent(wx.wxEVT_LEFT_UP))
    assert saves == []
    combo.SetSelection(2)
    combo.GetEventHandler().ProcessEvent(wx.CommandEvent(wx.wxEVT_CHOICE, combo.GetId()))
    _key(combo, wx.WXK_DOWN)
    app.Yield()

    assert frame.playlist_scope == "p1"
    assert saves == []

    # A subsequent mouse selection of the previewed item is one activation.
    combo.GetEventHandler().ProcessEvent(wx.MouseEvent(wx.wxEVT_LEFT_DOWN))
    choice = wx.CommandEvent(wx.wxEVT_CHOICE, combo.GetId())
    combo.GetEventHandler().ProcessEvent(choice)
    combo.GetEventHandler().ProcessEvent(choice)
    app.Yield()

    assert frame.playlist_scope == "p2"
    assert saves == ["p2"]
    assert wx.Window.FindFocus() is combo


def test_tab_traverses_before_refresh_and_focus_stays_on_categories(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo
    combo.SetSelection(2)

    event = _key(combo, wx.WXK_TAB)
    assert event.GetSkipped()
    assert saves == []
    assert frame.playlist_scope == "p1"
    combo.Navigate(wx.NavigationKeyEvent.IsForward)
    assert wx.Window.FindFocus() is frame.group_list

    app.Yield()
    assert frame.playlist_scope == "p2"
    assert saves == ["p2"]
    assert wx.Window.FindFocus() is frame.group_list
    assert frame._group_keys == ["All Channels", "Second"]
    assert frame.channel_list.GetCount() == 1


def test_tab_commits_choice_captured_before_later_preview(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo
    combo.SetSelection(2)

    _key(combo, wx.WXK_TAB)
    combo.Navigate(wx.NavigationKeyEvent.IsForward)
    combo.SetSelection(0)
    app.Yield()

    assert frame.playlist_scope == frame.config["playlist_scope"] == "p2"
    assert saves == ["p2"]
    assert frame._group_keys == ["All Channels", "Second"]
    assert wx.Window.FindFocus() is frame.group_list


def test_shift_tab_leaves_preview_and_traverses_back(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo
    combo.SetSelection(2)

    event = _key(combo, wx.WXK_TAB, shift=True)
    assert event.GetSkipped()
    combo.Navigate(wx.NavigationKeyEvent.IsBackward)
    app.Yield()

    assert frame.playlist_scope == "p1"
    assert saves == []
    assert wx.Window.FindFocus() is not combo


def test_escape_restores_active_choice_without_refresh(scope_frame):
    frame, saves, app = scope_frame
    combo = frame.playlist_scope_combo
    combo.SetSelection(2)

    _key(combo, wx.WXK_ESCAPE)
    app.Yield()

    assert combo.GetSelection() == 1
    assert frame.playlist_scope == "p1"
    assert saves == []
    assert wx.Window.FindFocus() is combo


def test_large_playlist_arrow_previews_do_no_scope_work_until_enter(scope_frame):
    frame, saves, app = scope_frame
    channels = M3uCacheMixin()._parse_m3u_return(build_playlist_text(100_000))
    assert len(channels) == 100_000
    for index, channel in enumerate(channels):
        channel["playlist-id"] = "p1" if index % 2 == 0 else "p2"
    frame.all_channels = channels
    frame.channels_by_group = group_channels(channels)
    frame._invalidate_playlist_index()
    combo = frame.playlist_scope_combo

    # EVT_CHOICE follows each native arrow selection. Neither that event nor
    # the matching key hook may rebuild the 100k-channel scope or save it.
    with (patch.object(frame, "_refresh_group_ui", wraps=frame._refresh_group_ui) as refresh,
          patch.object(frame, "_get_playlist_index", wraps=frame._get_playlist_index) as get_index,
          patch.object(frame, "scoped_all_channels", wraps=frame.scoped_all_channels) as scoped_all,
          patch.object(frame, "scoped_channels_by_group", wraps=frame.scoped_channels_by_group) as scoped_groups):
        previews = (2, 0, 1, 2) * 3
        assert len(previews) == 12
        for selection in previews:
            _key(combo, wx.WXK_DOWN)
            combo.SetSelection(selection)
            choice = wx.CommandEvent(wx.wxEVT_CHOICE, combo.GetId())
            combo.GetEventHandler().ProcessEvent(choice)
        app.Yield()

        assert saves == []
        assert refresh.call_count == get_index.call_count == scoped_all.call_count == scoped_groups.call_count == 0
        assert frame.playlist_scope == frame.config["playlist_scope"] == "p1"
        assert wx.Window.FindFocus() is combo

        _key(combo, wx.WXK_RETURN)
        _key(combo, wx.WXK_RETURN)
        app.Yield()

        assert saves == ["p2"]
        assert refresh.call_count == 1
        assert 1 <= scoped_all.call_count <= 3
        assert scoped_groups.call_count == 1
        assert get_index.call_count <= 4
        assert frame.playlist_scope == frame.config["playlist_scope"] == "p2"
        assert frame.channel_list.GetCount() == 50_000
        assert wx.Window.FindFocus() is combo


@pytest.mark.parametrize("all_playlists", [False, True])
def test_imported_categories_do_not_share_the_builtin_tree_nodes(scope_frame, all_playlists):
    import favorites

    frame, _saves, app = scope_frame
    channels = {
        group: {"name": "Station " + group, "group": group, "playlist-id": "p1",
                "url": "https://media.invalid/" + slug}
        for group, slug in (("All Channels", "all"), ("Favorites", "fav"), ("Favorites/Sports", "sports"))
    }
    frame.all_channels = list(channels.values())
    frame.channels_by_group = {group: [channel] for group, channel in channels.items()}
    if all_playlists:
        frame.playlist_scope = main.ALL_PLAYLISTS_SCOPE
    frame.favorite_keys = [favorites.channel_key(channels["Favorites/Sports"])]
    frame._favorite_key_set = set(frame.favorite_keys)
    frame._invalidate_favorites_cache()
    frame._refresh_group_ui()

    imported = (lambda group: ("playlist-group", "p1", group)) if all_playlists else (
        lambda group: ("category", group))
    tree = frame.group_list
    native_all_key = ("playlist-all", "p1") if all_playlists else "All Channels"
    for group, builtin in (("All Channels", native_all_key), ("Favorites", favorites.FAVORITES_GROUP)):
        index = frame._group_keys.index(imported(group))
        builtin_index = frame._group_keys.index(builtin)
        assert tree._index_items[index] != tree._index_items[builtin_index]
        assert tree.GetItemText(tree._index_items[index]) != tree.GetItemText(tree._index_items[builtin_index])
        tree.SetSelection(index)
        _key(tree, wx.WXK_RETURN)
        app.Yield()
        assert [row["data"] for row in frame.displayed] == [channels[group]]
    if not all_playlists:
        frame.favorite_keys.clear()
        frame._favorite_key_set.clear()
        frame._invalidate_favorites_cache()
        frame._update_favorites_group_row()
        assert favorites.FAVORITES_GROUP not in frame._group_keys
        assert ("category", "Favorites") in frame._group_keys


def test_vod_scope_change_discards_the_displayed_and_pending_catalogue(scope_frame, monkeypatch):
    frame, saves, app = scope_frame
    from types import SimpleNamespace

    pending = []
    monkeypatch.setattr(main.threading, "Thread", lambda *, target, daemon:
                        SimpleNamespace(start=lambda: pending.append(target)))
    channels = [dict(name=f"Film {scope}", group="Movies", url=f"https://media.invalid/{scope}",
                     **{"playlist-id": scope}) for scope in ("p1", "p2")]
    frame.all_channels = channels
    frame.view_mode = "vod"
    frame._schedule_media_probe = lambda *_args: None

    frame._load_vod_catalog()
    pending.pop()()  # The old result is queued on wx, but has not been installed.
    frame.on_playlist_scope_changed(None, "p2")
    app.Yield()
    assert saves == ["p2"]
    assert frame.vod_loading and frame.displayed == []
    assert len(pending) == 1
    pending.pop()()
    app.Yield()
    assert [row["data"]["playlist-id"] for row in frame.displayed] == ["p2"]
    assert wx.Window.FindFocus() == frame.playlist_scope_combo

    frame._set_view_mode("live")
    frame.on_playlist_scope_changed(None, "p1")
    assert not frame.vod_loaded
    frame._set_view_mode("vod")
    pending.pop()()
    app.Yield()
    assert [row["data"]["playlist-id"] for row in frame.displayed] == ["p1"]


@pytest.mark.parametrize("fails", [False, True])
def test_back_discards_a_late_xtream_episode_result(scope_frame, monkeypatch, fails):
    frame, _saves, app = scope_frame
    from types import SimpleNamespace

    pending, messages = [], []
    monkeypatch.setattr(main.threading, "Thread", lambda *, target, daemon:
                        SimpleNamespace(start=lambda: pending.append(target)))
    monkeypatch.setattr(main, "message_box", lambda *args: messages.append(args))
    frame._schedule_media_probe = lambda *_args: None
    frame.view_mode = "vod"
    frame.vod_current_group = "Series"
    series = {"kind": "series", "name": "Show", "series_id": 1, "provider-id": "p1"}
    frame.vod_groups = {"Series": [series]}
    frame.vod_group_order = ["Series"]
    frame.provider_clients = {"p1": main.XtreamCodesClient(
        main.XtreamCodesConfig("https://portal.invalid", "user", "password"))}

    def episodes(*args, **kwargs):
        if fails:
            raise OSError("old request failed")
        return [{"kind": "movie", "name": "Late Episode", "url": "https://media.invalid/episode"}]

    monkeypatch.setattr(main.vod, "xtream_series_episodes", episodes)
    frame._vod_open_series(series)
    assert frame.displayed[0]["type"] == "vod_back"
    pending.pop()()  # Queue delivery without running the GUI callback yet.
    frame._vod_go_back()
    app.Yield()
    assert frame.displayed[0]["type"] == "vod_series"
    assert not messages


@pytest.fixture
def tools_frame(scope_frame, monkeypatch):
    """The real window with both playlists shown and settings kept in memory."""
    frame, _saves, app = scope_frame
    monkeypatch.setattr(frame, "_save_tool_settings", frame.config.update)
    monkeypatch.setattr(frame, "_schedule_media_probe", lambda *_args: None)
    spoken = []
    monkeypatch.setattr(frame, "_show_playing_info", spoken.append)
    frame.playlist_scope = main.ALL_PLAYLISTS_SCOPE
    frame.config.pop("hidden_categories", None)
    frame.all_channels = [
        {"name": name, "group": group, "playlist-id": scope, "url": "http://h/" + name}
        for name, group, scope in (("b", "First", "p1"), ("a", "First", "p1"), ("c", "First", "p2"))]
    frame.channels_by_group = {"First": frame.all_channels}
    frame._invalidate_playlist_index()
    frame._refresh_group_ui()
    app.Yield()
    return frame, app, spoken


def test_hiding_a_category_hides_only_that_playlists_one(tools_frame):
    frame, app, _spoken = tools_frame
    frame.group_list.SetSelection(frame._group_keys.index(("playlist-group", "p1", "First")))
    pairs, name = frame._selected_category()
    assert (pairs, name) == ({("p1", "First")}, "First")
    assert frame._save_hidden_categories(pairs)
    app.Yield()
    assert [row["data"]["name"] for row in frame.displayed] == ["c"]
    assert ("playlist-group", "p1", "First") not in frame._group_keys
    assert frame._save_hidden_categories({("p1", "First"), ("p2", "First")})
    assert frame._group_keys == [] and "hidden" in frame.group_list.GetString(0)
    assert frame._save_hidden_categories(set())
    assert len(frame.displayed) == 3


def test_category_picker_hides_what_was_unchecked(tools_frame, monkeypatch):
    import viewing_tools_ui

    frame, _app, _spoken = tools_frame

    def uncheck_first(dialog):
        assert dialog.list.GetCount() == 2 and "One" in dialog.list.GetString(0)
        dialog.list.Check(0, False)
        return wx.ID_OK
    monkeypatch.setattr(viewing_tools_ui, "show_modal", uncheck_first)
    frame._choose_categories()
    assert frame.config["hidden_categories"] == [["p1", "First"]]


def test_sorted_list_is_the_order_channel_up_and_down_follow(tools_frame, monkeypatch):
    frame, _app, _spoken = tools_frame
    played = []
    monkeypatch.setattr(frame, "_play_live_channel", lambda channel: played.append(channel["name"]))
    frame.config["channel_sort"] = "name"
    frame._refresh_current_view()
    assert [row["data"]["name"] for row in frame.displayed] == ["a", "b", "c"]
    frame._internal_player_channel = frame.displayed[0]["data"]
    frame._step_channel(1)
    frame._step_channel(-1)
    assert played == ["b", "c"]
    # Not on screen any more: its own category is walked instead.
    frame.displayed = []
    frame._step_channel(1)
    assert played[-1] == "b"


def test_vod_tree_offers_everything_and_starred_titles(tools_frame, monkeypatch):
    import viewing_tools

    frame, app, _spoken = tools_frame
    monkeypatch.setattr(main, "save_config", lambda value: None)
    film = {"kind": "movie", "name": "Film", "url": "http://h/f", "provider-id": "p1", "added": "1"}
    show = {"kind": "series", "name": "Show", "series_id": 1, "provider-id": "p1", "added": "2"}
    frame.view_mode, frame.vod_loaded = "vod", True
    frame.vod_group_order, frame.vod_groups = ["Movies", "Series"], {"Movies": [film], "Series": [show]}
    frame._refresh_vod_group_ui()
    app.Yield()
    assert frame._vod_keys == [viewing_tools.ALL_VOD, "Movies", "Series"]
    assert [row["data"]["name"] for row in frame.displayed] == ["Film", "Show"]
    frame._vod_apply_filter("sho")
    assert [row["data"]["name"] for row in frame.displayed] == ["Show"]
    frame._toggle_favorite_selected()
    assert frame._vod_keys[1] == main.favorites.FAVORITES_GROUP
    assert "Favorite" in frame.channel_list.OnGetItemText(0, 0)
    frame._go_to_favorites()
    assert [row["data"]["name"] for row in frame.displayed] == ["Show"]
    frame._toggle_favorite_selected()
    assert main.favorites.FAVORITES_GROUP not in frame._vod_keys
    frame.config["channel_sort"] = "newest"
    frame._refresh_current_view()
    assert [row["data"]["name"] for row in frame.displayed] == ["Show", "Film"]
    frame.view_mode = "live"
