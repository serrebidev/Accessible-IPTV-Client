"""Channel order, hidden categories, channel up/down, media details and guide shifts."""
import ctypes
import gzip
import types
from unittest.mock import Mock

import pytest

import recorder
import viewing_tools as tools

wx = pytest.importorskip("wx")

import favorites  # noqa: E402
import main  # noqa: E402
import playlist  # noqa: E402
import viewing_tools_ui as ui  # noqa: E402


def ch(name, group="News", playlist_id="p", **extra):
    return {"name": name, "group": group, "playlist-id": playlist_id, "url": "u:" + name, **extra}


def names(channels):
    return [row["name"] for row in channels]


def test_sort_modes_keep_unknown_values_in_playlist_order():
    rows = [ch("b", number="10"), ch("C"), ch("a", number="9", added="5"), ch("d", added="nan")]
    assert tools.sort_channels(rows, "playlist") is rows
    assert tools.sort_channels(rows, "junk from a config file") is rows
    assert names(tools.sort_channels(rows, "name")) == ["a", "b", "C", "d"]
    assert names(tools.sort_channels(rows, "number")) == ["a", "b", "C", "d"]
    assert names(tools.sort_channels(rows, "newest")) == ["a", "b", "C", "d"]


def test_hidden_categories_belong_to_one_playlist():
    rows = [ch("one"), ch("two", playlist_id="q"), ch("three", group="Sport")]
    groups = {"News": rows[:2], "Sport": rows[2:]}
    hidden = tools.normalize_hidden([["p", "News"], ["q", "Sport"], "junk", [1, 2]])
    assert names(tools.visible_channels(rows, hidden)) == ["two", "three"]
    shown = tools.visible_groups(groups, hidden)
    assert names(shown["News"]) == ["two"] and shown["Sport"] == rows[2:]
    assert "News" not in tools.visible_groups(groups, tools.normalize_hidden([["p", "News"], ["q", "News"]]))
    # A hidden film category with the same name leaves live channels alone.
    assert tools.visible_groups(groups, tools.normalize_hidden([["vod", "News"]])) is groups


def test_channel_step_wraps_and_survives_a_reload():
    rows = [ch("a"), ch("b"), ch("c")]
    assert tools.adjacent_channel(rows, rows[2], 1) is rows[0]
    assert tools.adjacent_channel(rows, dict(rows[0]), -1) is rows[2]
    assert tools.adjacent_channel(rows, ch("gone"), 1) is None
    assert tools.adjacent_channel([], rows[0], 1) is None


@pytest.mark.parametrize("value, expected", [(90, 90), (-60, -60), (True, 0), ("60", 0), (99999, 0)])
def test_guide_shift_rejects_junk(value, expected):
    assert tools.guide_shift({"k": value}, "k") == expected


def test_guide_shift_crosses_midnight():
    assert tools.shift_utc("20261231233000", 60) == "20270101003000"
    assert tools.shift_utc(None, 60) is None


def test_media_details_survive_odd_panel_answers():
    text = tools.media_details("Film", {"info": {"plot": "A &amp; B", "genre": ["Drama", None], "rating": 0}})
    assert "Film" in text and "A & B" in text and "Drama" in text and "Rating" not in text
    for payload in (None, [], {"info": []}):
        assert "Film" in tools.media_details("Film", payload)


def test_imported_guide_times_are_shifted_and_force_a_new_import(tmp_path):
    guide = tmp_path / "g.xml.gz"
    with gzip.open(guide, "wt", encoding="utf-8") as handle:
        handle.write('<tv><channel id="1"><display-name>One</display-name></channel>'
                     '<programme channel="1" start="20300101100000 +0000" stop="20300101110000 +0000">'
                     '<title>Show</title></programme></tv>')
    source = str(guide)
    shifts = {playlist.source_name_key(source): -60}
    db = playlist.EPGDatabase(str(tmp_path / "e.db"))
    try:
        db.guide_shifts = shifts
        assert db.import_epg_xml([source]) == 1
        assert [tuple(r) for r in db.conn.execute("SELECT start, end FROM programmes")] == [
            ("20300101090000", "20300101100000")]
    finally:
        db.close()
    client = types.SimpleNamespace(config={})
    plain = main.IPTVClient._hash_epg_sources(client, [source])
    client.config = {"epg_time_shifts": shifts}
    assert main.IPTVClient._hash_epg_sources(client, [source]) != plain


def test_mp4_film_subtitles_are_converted_for_mkv():
    film = recorder.build_ffmpeg_command("ffmpeg", "http://h/movie/u/p/1.mp4?x=1", "o.mkv", "provider_mkv", {})
    assert film[film.index("-c:s") + 1] == "srt" and "-dn" in film
    live = recorder.build_ffmpeg_command("ffmpeg", "http://h/live/u/p/1.ts", "o.mkv", "provider_mkv", {})
    assert "-c:s" not in live


def step_client(rows, **extra):
    client = types.SimpleNamespace(
        view_mode="live", displayed=[{"type": "channel", "data": row} for row in rows],
        channel_list=Mock(), _play_live_channel=Mock(), _show_playing_info=Mock(),
        _recent_channels=lambda: [], _selected_channel=lambda: rows[1],
        _source_for_group=lambda key: [], _in_chosen_order=lambda items: items, **extra)
    return client


def test_step_plays_the_neighbour_and_moves_the_selection():
    rows = [ch("a"), ch("b"), ch("c")]
    client = step_client(rows, _internal_player_channel=rows[1])
    ui.ViewingToolsMixin._step_channel(client, 1)
    client._play_live_channel.assert_called_once_with(rows[2])
    client.channel_list.SetSelection.assert_called_once_with(2)


def test_step_leaves_a_playing_film_alone():
    rows = [ch("a"), ch("b")]
    client = step_client(rows, _internal_player_channel=rows[0], _internal_player_stream_kind="vod")
    ui.ViewingToolsMixin._step_channel(client, 1)
    client._play_live_channel.assert_not_called()


def test_last_channel_plays_once_and_never_over_a_users_choice(monkeypatch):
    monkeypatch.setattr(ui.wx, "CallAfter", lambda fn, *args: fn(*args))
    play = ui.ViewingToolsMixin._play_last_channel_at_start
    client = types.SimpleNamespace(config={"play_last_channel_at_start": True},
                                   _recent_channels=lambda: ["last"], _play_live_channel=Mock())
    play(client)
    play(client)
    client._play_live_channel.assert_called_once_with("last")
    busy = types.SimpleNamespace(config={"play_last_channel_at_start": True}, _continuation_request=1,
                                 _recent_channels=lambda: ["last"], _play_live_channel=Mock())
    play(busy)
    busy._play_live_channel.assert_not_called()


@pytest.fixture(scope="module")
def host():
    app = wx.GetApp() or wx.App()
    frame = wx.Frame(None)
    yield frame
    frame.Destroy()
    app.Yield()


def test_dialogs_build_and_report_only_changes(host):
    dialog = ui.PlaybackSettingsDialog(host, {"internal_player_buffer_seconds": 0.5,
                                              "internal_player_max_buffer_seconds": 30.0})
    try:
        assert dialog.changes() == {"play_last_channel_at_start": False}
        dialog.fields["playlist_refresh_hours"][0].SetValue(12)
        assert dialog.changes()["playlist_refresh_hours"] == 12
    finally:
        dialog.Destroy()
    dialog = ui.GuideShiftDialog(host, ["a", "b"], [0, 30])
    try:
        dialog.minutes.SetValue(60)
        dialog.list.SetSelection(1)
        dialog._select(None)
        assert dialog.minutes.GetValue() == 30 and dialog.values() == [60, 30]
    finally:
        dialog.Destroy()
    dialog = ui.CategoriesDialog(host, ["a", "b"], [1])
    try:
        assert dialog.list.GetCheckedItems() == (1,)
    finally:
        dialog.Destroy()


@pytest.mark.parametrize("dialog_cls, source", [
    (playlist.XtreamCodesDialog, {"type": "xtream", "id": "keep", "name": "N", "base_url": "http://h",
                                  "username": "u", "password": "p", "stream_type": "m3u", "output": "m3u8",
                                  "auto_epg": False}),
    (playlist.StalkerPortalDialog, {"type": "stalker", "id": "keep", "name": "N", "base_url": "http://h",
                                    "username": "", "password": "", "mac": "00:1A:79:00:00:01",
                                    "auto_epg": False}),
])
def test_editing_an_account_changes_nothing_by_itself(host, dialog_cls, source):
    dialog = dialog_cls(host, source)
    try:
        assert {**source, **dialog.get_data()} == source
    finally:
        dialog.Destroy()


def test_vod_all_and_favorite_categories(host):
    film, series = ch("Film", kind="movie"), ch("Show", kind="series")
    client = types.SimpleNamespace(config={"hidden_categories": [["vod", "B"]]}, vod_group_order=["A", "B"],
                                   vod_groups={"A": [film], "B": [series]},
                                   _favorite_key_set={favorites.channel_key(series)})
    items = main.IPTVClient._vod_items
    assert items(client, tools.ALL_VOD) == [film]
    assert items(client, favorites.FAVORITES_GROUP) == [series]
    assert items(client, "A") == [film]


def test_track_reader_reads_the_shared_pointer_layout():
    import vlc_tracks

    # libvlc_media_track_t on 64-bit: six ints, one shared pointer, bitrate, two strings.
    if ctypes.sizeof(ctypes.c_void_p) == 8:
        assert ctypes.sizeof(vlc_tracks._Track) == 56
