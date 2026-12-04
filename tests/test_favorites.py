"""Tests for favorite channels (favorites.py).

The point of these is the identity rule. A favorite is stored in the config file and
looked up again after the next playlist refresh, so the key must not be built from
anything the provider regenerates -- above all not the resolved stream URL, which
carries the account credentials and changes on every resolve.
"""

import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import favorites  # noqa: E402


XTREAM = {
    "name": "BBC One HD",
    "group": "UK",
    "provider-type": "xtream",
    "provider-id": "prov-1",
    "stream-id": "4242",
    "tvg-id": "bbc1.uk",
    "url": "http://panel.example/live/user/pass/4242.ts",
}


class TestChannelKey:
    def test_key_survives_a_url_change(self):
        refreshed = dict(XTREAM, url="http://panel.example/live/user/newpass/4242.ts")
        assert favorites.channel_key(refreshed) == favorites.channel_key(XTREAM)

    def test_key_carries_no_credentials(self):
        key = favorites.channel_key(XTREAM)
        assert "pass" not in key
        assert "user" not in key
        assert "http" not in key

    def test_key_separates_two_providers_with_the_same_channel(self):
        other = dict(XTREAM, **{"provider-id": "prov-2"})
        assert favorites.channel_key(other) != favorites.channel_key(XTREAM)

    def test_key_separates_two_streams_from_one_provider(self):
        other = dict(XTREAM, **{"stream-id": "4243", "name": "BBC Two HD"})
        assert favorites.channel_key(other) != favorites.channel_key(XTREAM)

    def test_plain_m3u_channel_keys_on_its_name(self):
        assert favorites.channel_key({"name": "Sky News"}) == "Sky News"

    def test_underscore_field_spellings_are_accepted(self):
        assert favorites.channel_key({"tvg_name": "Dave"}) == "Dave"
        assert favorites.channel_key({"name": "Dave", "stream_id": "7"}) == "7|Dave"

    def test_nothing_to_key_on_returns_empty(self):
        assert favorites.channel_key({}) == ""
        assert favorites.channel_key({"url": "http://example/x.ts"}) == ""
        assert favorites.channel_key(None) == ""
        assert favorites.channel_key("not a channel") == ""

    def test_a_pipe_in_a_name_cannot_stand_in_for_two_fields(self):
        """Names do contain "|": "ITV|1" as one name must not key the same as
        tvg-id "ITV" plus name "1", or starring one stars the other and
        un-starring removes both."""
        named = favorites.channel_key({"name": "ITV|1"})
        split = favorites.channel_key({"tvg-id": "ITV", "name": "1"})
        assert named != split

        keys, _added = favorites.toggle([], {"name": "ITV|1"})
        assert favorites.filter_channels([{"tvg-id": "ITV", "name": "1"}], keys) == []
        keys, _added = favorites.toggle(keys, {"tvg-id": "ITV", "name": "1"})
        assert len(keys) == 2

    def test_a_backslash_cannot_escape_the_separator(self):
        """Without escaping the escape character, "a\" + "b" joins to the
        same text as the single field "a|b"."""
        assert (favorites.channel_key({"provider-type": "a\\", "provider-id": "b"})
                != favorites.channel_key({"provider-type": "a|b"}))


class TestNormalize:
    def test_drops_blanks_duplicates_and_non_strings(self):
        assert favorites.normalize(["a", "a", "  ", None, 7, " b "]) == ["a", "b"]

    def test_missing_or_wrong_typed_config_value(self):
        assert favorites.normalize(None) == []
        assert favorites.normalize([]) == []
        # A bare string in the config file is not a one-item list of keys.
        assert favorites.normalize("a,b") == []


class TestFilterChannels:
    def test_returns_playlist_order_not_favorited_order(self):
        channels = [{"name": n} for n in ("A", "B", "C", "D")]
        picked = favorites.filter_channels(channels, ["D", "B"])
        assert [ch["name"] for ch in picked] == ["B", "D"]

    def test_unknown_keys_are_ignored(self):
        channels = [{"name": "A"}]
        assert favorites.filter_channels(channels, ["A", "gone"]) == [{"name": "A"}]

    def test_no_keys_or_no_channels(self):
        assert favorites.filter_channels([{"name": "A"}], []) == []
        assert favorites.filter_channels([], ["A"]) == []

    def test_same_name_in_two_categories_is_one_favorite(self):
        # Deliberate: marking "BBC One" means the channel, not one row of it.
        channels = [{"name": "BBC One", "group": "UK"}, {"name": "BBC One", "group": "News"}]
        assert len(favorites.filter_channels(channels, ["BBC One"])) == 2


class TestToggle:
    def test_add_then_remove_round_trips(self):
        keys, added = favorites.toggle([], XTREAM)
        assert added is True
        assert keys == [favorites.channel_key(XTREAM)]
        keys, added = favorites.toggle(keys, XTREAM)
        assert added is False
        assert keys == []

    def test_adding_appends_and_keeps_existing_order(self):
        keys, _added = favorites.toggle(["first"], {"name": "Second"})
        assert keys == ["first", "Second"]

    def test_unkeyable_channel_changes_nothing(self):
        keys, added = favorites.toggle(["first"], {"url": "http://example/x.ts"})
        assert added is False
        assert keys == ["first"]


def test_favorites_group_sentinel_is_english():
    # Stored and compared in English like the "All Channels" sentinel, so a language
    # change cannot orphan the category.
    assert favorites.FAVORITES_GROUP == "Favorites"


# --------------------------------------------------------------------------- #
# Category wiring in the main frame
#
# These drive the real IPTVClient methods against a namespace double, the same way
# tests/test_search_filter.py does, because the part that breaks is never the key
# rule -- it is the sentinel category being out of step with the list beside it.
# --------------------------------------------------------------------------- #
from types import SimpleNamespace  # noqa: E402


class FakeListBox:
    def __init__(self, items=None, selection=0):
        self.items = list(items or [])
        self.selection = selection

    def GetSelection(self):
        return self.selection

    def SetSelection(self, index):
        self.selection = index

    def GetCount(self):
        return len(self.items)

    def GetString(self, index):
        return self.items[index]

    def Insert(self, item, pos):
        self.items.insert(pos, item)

    def SetString(self, pos, item):
        self.items[pos] = item

    def Delete(self, pos):
        self.items.pop(pos)


def _client(favorite_names=(), all_names=("A", "B", "C"), group="All Channels",
            group_items=("All Channels (3)", "UK (3)"), selection=0):
    from main import IPTVClient

    channels = [{"name": name} for name in all_names]
    keys = [favorites.channel_key({"name": name}) for name in favorite_names]
    client = SimpleNamespace(
        view_mode="live",
        playlist_scope="",
        playlist_sources=[],
        all_channels=channels,
        channels_by_group={"UK": channels},
        current_group=group,
        favorite_keys=keys,
        _favorite_key_set=set(keys),
        _favorites_cache=None,
        _group_keys=[item.split(" (")[0] for item in group_items],
        group_list=FakeListBox(group_items, selection=selection),
    )
    for name in ("_favorite_channels", "_invalidate_favorites_cache", "_source_for_group",
                 "_favorites_group_label", "_update_favorites_group_row",
                 "_decorate_channel_label", "_is_favorite", "_now_playing_suffix",
                 "scoped_all_channels", "scoped_channels_by_group"):
        setattr(client, name, _bind(IPTVClient, name, client))
    return client


def _bind(cls, name, instance):
    method = getattr(cls, name)
    return lambda *args, **kwargs: method(instance, *args, **kwargs)


class TestCategoryWiring:
    def test_source_for_group_serves_each_sentinel(self):
        client = _client(favorite_names=["B"])
        assert client._source_for_group("All Channels") == client.all_channels
        assert client._source_for_group(favorites.FAVORITES_GROUP) == [{"name": "B"}]
        assert client._source_for_group("UK") == client.all_channels
        assert client._source_for_group("nonexistent") == []

    def test_favorites_are_cached_until_invalidated(self):
        client = _client(favorite_names=["B"])
        first = client._favorite_channels()
        assert client._favorite_channels() is first
        client._invalidate_favorites_cache()
        assert client._favorite_channels() is not first

    def test_first_favorite_inserts_the_category_second(self):
        client = _client(favorite_names=["B"])
        client._update_favorites_group_row()
        assert client._group_keys == ["All Channels", favorites.FAVORITES_GROUP, "UK"]
        assert client.group_list.items[1].endswith("(1)")

    def test_inserting_keeps_the_selected_category_selected(self):
        client = _client(favorite_names=["B"], selection=1)  # "UK" is selected
        client._update_favorites_group_row()
        assert client.group_list.GetString(client.group_list.GetSelection()).startswith("UK")

    def test_an_extra_favorite_only_relabels_the_row(self):
        client = _client(favorite_names=["A", "B"],
                         group_items=("All Channels (3)", "Favorites (1)", "UK (3)"))
        client._group_keys = ["All Channels", favorites.FAVORITES_GROUP, "UK"]
        client._update_favorites_group_row()
        assert client._group_keys == ["All Channels", favorites.FAVORITES_GROUP, "UK"]
        assert client.group_list.items[1].endswith("(2)")

    def test_removing_the_last_favorite_drops_the_category(self):
        client = _client(favorite_names=[],
                         group_items=("All Channels (3)", "Favorites (1)", "UK (3)"),
                         group=favorites.FAVORITES_GROUP, selection=1)
        client._group_keys = ["All Channels", favorites.FAVORITES_GROUP, "UK"]
        client._update_favorites_group_row()
        assert favorites.FAVORITES_GROUP not in client._group_keys
        # The category the user was on has gone, so they land on All Channels
        # rather than on a stale selection.
        assert client.group_list.GetSelection() == 0
        assert client.current_group == "All Channels"

    def test_nothing_happens_while_the_playlist_is_still_loading(self):
        client = _client(favorite_names=["B"], group_items=("Loading playlists...",))
        client._group_keys = []
        client._update_favorites_group_row()
        assert client.group_list.items == ["Loading playlists..."]

    def test_nothing_happens_in_the_vod_view(self):
        client = _client(favorite_names=["B"])
        client.view_mode = "vod"
        client._update_favorites_group_row()
        assert favorites.FAVORITES_GROUP not in client._group_keys


class TestRowLabels:
    def test_a_favorite_is_marked_in_an_ordinary_category(self):
        client = _client(favorite_names=["B"])
        assert client._decorate_channel_label("B", {"name": "B"}) != "B"
        assert client._decorate_channel_label("B", {"name": "B"}).startswith("B")
        assert client._decorate_channel_label("A", {"name": "A"}) == "A"

    def test_no_marker_inside_the_favorites_category(self):
        client = _client(favorite_names=["B"], group=favorites.FAVORITES_GROUP)
        assert client._decorate_channel_label("B", {"name": "B"}) == "B"

    def test_no_marker_at_all_without_favorites(self):
        client = _client()
        assert client._decorate_channel_label("A", {"name": "A"}) == "A"


class TestNowPlayingSuffix:
    def _client_with_labels(self, labels, **kwargs):
        client = _client(**kwargs)
        client.view_mode = "live"
        client.config = {"epg_enabled": True}
        client._now_playing_labels = labels
        return client

    def test_the_on_air_programme_is_appended_to_the_row(self):
        client = self._client_with_labels({"a": " — News (20:00–21:00)"})
        assert client._decorate_channel_label("A", {"name": "A"}) == "A — News (20:00–21:00)"

    def test_unknown_channels_are_untouched(self):
        client = self._client_with_labels({"a": " — News"})
        assert client._decorate_channel_label("B", {"name": "B"}) == "B"

    def test_vod_rows_never_carry_a_live_programme(self):
        client = self._client_with_labels({"a": " — News"})
        client.view_mode = "vod"
        assert client._decorate_channel_label("A", {"name": "A"}) == "A"

    def test_no_suffix_when_epg_is_disabled(self):
        client = self._client_with_labels({"a": " — News"})
        client.config = {"epg_enabled": False}
        assert client._decorate_channel_label("A", {"name": "A"}) == "A"

    def test_the_favorite_marker_comes_before_the_programme(self):
        client = self._client_with_labels({"b": " — News"}, favorite_names=["B"])
        label = client._decorate_channel_label("B", {"name": "B"})
        assert label.index("(Favorite)") < label.index("News")


class TestNowPlayingMatching:
    """Channels whose playlist name differs from the EPG name must still match."""

    def _client_with_epg(self, channels):
        from main import IPTVClient  # noqa: F401  (bound below)
        client = _client()
        client.view_mode = "live"
        client.config = {"epg_enabled": True}
        client.all_channels = [
            {"name": "TVP 1 HD", "tvg-id": "", "tvg-name": ""},
            {"name": "Renamed Feed", "tvg-id": "Epg-2.TV", "tvg-name": ""},
            {"name": "Totally Unrelated", "tvg-id": "", "tvg-name": "Discovery Channel"},
        ]
        for name in ("_build_now_playing_labels", "_programme_label"):
            setattr(client, name, _bind(IPTVClient, name, client))
        return client

    def test_noise_words_do_not_block_the_match(self):
        client = self._client_with_epg(None)
        channels = {
            "epg-1": {"display_name": "TVP 1",
                      "now": {"title": "News", "start": "20260907200000", "end": "20260907210000"},
                      "next": {"title": "Film", "start": "20260907210000", "end": "20260907230000"}},
        }
        labels = client._build_now_playing_labels(channels)
        assert labels["tvp 1"].startswith(" — News (")
        assert "Next: Film (" in labels["tvp 1"]

    def test_tvg_id_beats_the_display_name(self):
        client = self._client_with_epg(None)
        channels = {
            "epg-2": {"display_name": "Totally Different",
                      "now": {"title": "Show A", "start": "20260907200000", "end": "20260907210000"}},
        }
        labels = client._build_now_playing_labels(channels)
        assert labels["renamed feed\x1fepg-2.tv"].startswith(" — Show A (")

    def test_same_named_channels_keep_their_own_programmes(self):
        """Several "CBC News" feeds with different guides each show their own."""
        from main import IPTVClient
        client = self._client_with_epg(None)
        client.all_channels = [
            {"name": "CBC News", "tvg-id": "1"},
            {"name": "CBC News", "tvg-id": "2"},
        ]
        channels = {
            "1": {"display_name": "CBC News",
                  "now": {"title": "Toronto", "start": "20260907200000", "end": "20260907210000"}},
            "2": {"display_name": "CBC News",
                  "now": {"title": "Calgary", "start": "20260907200000", "end": "20260907210000"}},
        }
        client._now_playing_labels = client._build_now_playing_labels(channels)
        client._now_playing_lock = threading.Lock()
        suffix = _bind(IPTVClient, "_now_playing_suffix", client)
        assert "Toronto" in suffix(client.all_channels[0])
        assert "Calgary" in suffix(client.all_channels[1])

    def test_a_known_guide_with_nothing_on_does_not_borrow_a_namesake(self):
        """A channel with its own (currently empty) guide gets no label, not a namesake's."""
        client = self._client_with_epg(None)
        client.all_channels = [{"name": "Hours HD", "tvg-id": "4717"}]
        channels = {
            "9": {"display_name": "Hours",
                  "now": {"title": "Basketball", "start": "20260907200000", "end": "20260907210000"}},
        }
        assert client._build_now_playing_labels(channels, known_ids={"4717", "9"}) == {}
        # A tvg-id the guide does not know still falls back to the name.
        assert client._build_now_playing_labels(channels, known_ids={"9"})

    def test_names_made_of_strip_tags_still_get_a_label(self):
        client = self._client_with_epg(None)
        client.all_channels = [{"name": "USA", "tvg-id": "6968"}]
        channels = {
            "6968": {"display_name": "USA Network",
                     "now": {"title": "SVU", "start": "20260907200000", "end": "20260907210000"}},
        }
        labels = client._build_now_playing_labels(channels)
        assert labels["usa\x1f6968"].startswith(" — SVU (")

    def test_tvg_name_matches_when_the_name_does_not(self):
        client = self._client_with_epg(None)
        channels = {
            "epg-3": {"display_name": "Discovery Channel",
                      "now": {"title": "Doc", "start": "20260907200000", "end": "20260907210000"}},
        }
        labels = client._build_now_playing_labels(channels)
        assert labels["totally unrelated"].startswith(" — Doc (")


class TestNowPlayingDescriptions:
    """The description map behind the channel list's Tab-reachable field."""

    def _client_with_epg(self):
        from main import IPTVClient
        client = _client()
        client.view_mode = "live"
        client.config = {"epg_enabled": True}
        client.all_channels = [
            {"name": "TVP 1 HD", "tvg-id": "", "tvg-name": ""},
            {"name": "No Guide", "tvg-id": "", "tvg-name": ""},
        ]
        setattr(client, "_build_now_playing_descriptions",
                lambda *a, **k: IPTVClient._build_now_playing_descriptions(client, *a, **k))
        return client

    def test_descriptions_carry_the_on_air_text(self):
        client = self._client_with_epg()
        channels = {
            "epg-1": {"display_name": "TVP 1",
                      "now": {"title": "News", "start": "20260907200000",
                              "end": "20260907210000",
                              "description": "The evening news with everything that matters."}},
        }
        desc = client._build_now_playing_descriptions(channels)
        assert desc == {"tvp 1": "The evening news with everything that matters."}

    def test_empty_descriptions_are_absent(self):
        client = self._client_with_epg()
        channels = {
            "epg-1": {"display_name": "TVP 1",
                      "now": {"title": "News", "start": "20260907200000",
                              "end": "20260907210000", "description": ""}},
        }
        assert client._build_now_playing_descriptions(channels) == {}


# --------------------------------------------------------------------------- #
# Del removes a favorite
#
# Reported: a favorite could not be deleted with the Del key; only Ctrl+D or
# the context menu took it out of Favorites.
# --------------------------------------------------------------------------- #
class TestDeleteKey:
    @staticmethod
    def _deleting_client(selected, favorite_names):
        from main import IPTVClient

        client = _client(favorite_names=favorite_names)
        client.toggled = []
        client._selected_channel = lambda: {"name": selected}
        client._toggle_favorite = lambda channel: client.toggled.append(channel["name"])
        client._remove_favorite_selected = _bind(IPTVClient, "_remove_favorite_selected", client)
        return client

    @staticmethod
    def _press(client, key, modifiers=False):
        from main import IPTVClient

        skipped = []
        event = SimpleNamespace(GetKeyCode=lambda: key, HasAnyModifiers=lambda: modifiers,
                                Skip=lambda: skipped.append(True))
        IPTVClient._on_channel_key_down(client, event)
        return skipped

    def test_del_removes_a_favorite(self):
        import main

        client = self._deleting_client("B", ["B"])
        assert self._press(client, main.wx.WXK_DELETE) == []
        assert client.toggled == ["B"]

    def test_the_numpad_del_key_too(self):
        import main

        client = self._deleting_client("B", ["B"])
        assert self._press(client, main.wx.WXK_NUMPAD_DELETE) == []
        assert client.toggled == ["B"]

    def test_del_on_an_ordinary_channel_is_left_alone(self):
        import main

        client = self._deleting_client("A", ["B"])
        assert self._press(client, main.wx.WXK_DELETE) == [True]
        assert client.toggled == []

    def test_shift_del_is_not_taken(self):
        import main

        client = self._deleting_client("B", ["B"])
        assert self._press(client, main.wx.WXK_DELETE, modifiers=True) == [True]
        assert client.toggled == []


def test_stalker_favorites_and_history_distinguish_same_name_and_keep_safe_legacy_keys(monkeypatch):
    from types import SimpleNamespace
    import main

    def portal(identifier, command):
        return {"name": "News", "provider-type": "stalker", "provider-id": "portal", "url": "",
                "provider-data": {"id": identifier, "cmd": command}}

    a = portal(1, "auto https://example.invalid/first")
    b = portal(2, "auto https://example.invalid/second")
    without_id = portal(None, "auto https://example.invalid/other")
    updated_b = portal("2", "auto https://example.invalid/new-address")
    channels = [a, b, without_id]
    old = favorites.legacy_channel_key(b)
    key = favorites.channel_key(b)
    assert len({favorites.channel_key(ch) for ch in channels}) == 3
    assert favorites.channel_key(updated_b) == key and "https" not in key

    assert favorites.resolve_legacy_keys([old], channels) == [old]
    assert favorites.filter_channels(channels, [old]) == []
    assert favorites.resolve_legacy_keys([old], [b, updated_b]) == [key]
    assert favorites.toggle([old], b, channels=[b]) == ([], False)
    keys, added = favorites.toggle([old], b, channels=channels)
    assert added and favorites.filter_channels(channels, keys) == [b]
    assert favorites.toggle(keys, b, channels=channels) == ([old], False)

    frame = SimpleNamespace(config={}, all_channels=channels, recent_channel_keys=[old])
    monkeypatch.setattr(main, "save_config", lambda _config: None)
    assert main.IPTVClient._recent_channels(frame) == []
    frame.all_channels = [b]
    assert main.IPTVClient._recent_channels(frame) == [b]
    frame.all_channels = channels
    main.IPTVClient._remember_played_channel(frame, b)
    assert main.IPTVClient._recent_channels(frame) == [b]
    main.IPTVClient._remember_played_channel(frame, a)
    assert main.IPTVClient._recent_channels(frame) == [a, b]
    assert len(set(favorites.history_labels([a, b], {"portal": "Home"}))) == 2
