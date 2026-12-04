import json
import threading
import time
import types

import main
import pytest


def _app(sources):
    app = types.SimpleNamespace(playlist_sources=sources, spoken=[], loads=[])
    app._speak = app.spoken.append
    app.start_playlist_load = lambda only=None: app.loads.append(only)
    return app


def _refresh_app(sources, previous_channels=()):
    """A frame stub carrying what a playlist refresh touches."""
    app = types.SimpleNamespace()
    app.config = {"playlists": list(sources)}
    app._playlist_load_token = 1
    app.all_channels = list(previous_channels)
    app.channels_by_group = {}
    app.provider_clients = {}
    app.provider_epg_sources = []
    app.playlist_epg_by_source = {}
    app.vod_loaded = True
    app.vod_groups = {}
    app.vod_group_order = []
    app.view_mode = "live"
    app.spoken = []
    app._speak = app.spoken.append
    app._program_match_cache = None
    app._parsed_cache_path_for_key = lambda _key: ""
    app._invalidate_favorites_cache = lambda: None
    app.reload_epg_sources = lambda: None
    app._fill_playlist_scope_combo = lambda: None
    app._refresh_group_ui = lambda: None
    app._cleanup_cache_and_channels = lambda caches: None
    app.start_refresh_timer = lambda: None
    app._schedule_auto_update_check = lambda: None
    app._announce_playlists_refreshed = "Playlist refreshed: Sports"
    app._announce_playlists_refresh_failed = "Playlist refresh failed: Sports"
    return app


def test_refresh_drops_the_downloaded_copy_and_reloads_only_that_playlist(tmp_path, monkeypatch):
    url = "http://example.com/tv.m3u"
    cached = tmp_path / "tv.m3u"
    cached.write_text("#EXTM3U", encoding="utf-8")
    monkeypatch.setattr(main, "get_cache_path_for_url", lambda _u: str(cached))
    app = _app([url, "http://example.com/other.m3u"])

    main.IPTVClient._refresh_playlist_sources(app, [url], "Sports")

    assert not cached.exists()
    assert app.loads == [[url]]
    assert "Sports" in app.spoken[0]
    assert "Sports" in app._announce_playlists_refreshed


def test_refresh_after_select_all_reloads_everything(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "get_cache_path_for_url", lambda _u: str(tmp_path / "x.m3u"))
    sources = ["http://example.com/a.m3u", "http://example.com/b.m3u"]
    app = _app(sources)

    main.IPTVClient._refresh_playlist_sources(app, list(sources), None)

    assert app.loads == [None]


def test_refresh_of_an_unsaved_playlist_asks_for_ok_first():
    app = _app(["http://example.com/saved.m3u"])

    main.IPTVClient._refresh_playlist_sources(app, ["http://example.com/new.m3u"], "New")

    assert app.loads == []
    assert len(app.spoken) == 1


def test_a_failed_refresh_keeps_the_channels_and_says_it_failed(monkeypatch, tmp_path):
    """A playlist that cannot be downloaded must not disappear.

    The refresh dropped every channel of the source it failed to fetch and
    announced "Playlist refreshed", so a provider that was briefly down took
    the user's channels with it. The channels the source had are kept, and
    the failure is announced.
    """
    url = "http://example.invalid/tv.m3u"
    monkeypatch.setattr(main, "get_cache_path_for_url", lambda _u: str(tmp_path / "tv.m3u"))
    monkeypatch.setattr(main, "save_config", lambda _cfg: None)
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))

    def _boom(*_args, **_kwargs):
        raise OSError("the provider is down")

    monkeypatch.setattr(main.urllib.request, "urlopen", _boom)

    scope_id = main._source_scope_id(url)
    previous = [{"name": "Sports 1", "url": "http://example/1", "playlist-id": scope_id}]
    app = _refresh_app([url], previous)

    main.IPTVClient._do_playlist_refresh(
        app, 1, only=[url], keep=(list(previous), {}, {}, {}))

    assert [ch["name"] for ch in app.all_channels] == ["Sports 1"]
    assert app.spoken == ["Playlist refresh failed: Sports"]


@pytest.mark.parametrize("kind", ["remote", "local", "parse-error"])
def test_a_failed_full_refresh_keeps_the_channels_and_header_guides(monkeypatch, tmp_path, kind):
    """The same holds for the full reload the refresh timer runs.

    A source that cannot be fetched keeps the channels it had, so one broken
    download cannot empty a playlist.
    """
    local = tmp_path / "source.m3u"
    url = "http://example.invalid/tv.m3u" if kind == "remote" else str(local)
    if kind == "parse-error":
        local.write_text('#EXTM3U x-tvg-url="https://example.invalid/new.xml"\n', encoding="utf-8")
    monkeypatch.setattr(main, "get_cache_path_for_url", lambda _u: str(tmp_path / "tv.m3u"))
    monkeypatch.setattr(main, "save_config", lambda _cfg: None)
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))

    def _boom(*_args, **_kwargs):
        if kind == "parse-error":
            raise OSError()
        raise OSError("the provider is down")

    monkeypatch.setattr(main.urllib.request, "urlopen", _boom)

    scope_id = main._source_scope_id(url)
    previous = [{"name": "Sports 1", "url": "http://example/1", "playlist-id": scope_id}]
    app = _refresh_app([url], previous)
    app.playlist_epg_by_source = {
        url: ["https://example.invalid/guide.xml"],
        "https://example.invalid/removed.m3u": ["https://example.invalid/removed.xml"],
    }
    app.reload_epg_sources = types.MethodType(main.IPTVClient.reload_epg_sources, app)
    _bind_playlist_cache(app, tmp_path / "parsed.json", f"file:{local}")
    parse = app._parse_m3u_return
    app._parse_m3u_return = _boom
    spoken = []
    finished = threading.Event()

    def _speak(message):
        spoken.append(message)
        finished.set()

    app._speak = _speak
    app._cancel_epg_autostart_timer = lambda: None
    app._do_playlist_refresh = types.MethodType(main.IPTVClient._do_playlist_refresh, app)
    app.start_playlist_load = types.MethodType(main.IPTVClient.start_playlist_load, app)

    app.start_playlist_load()

    assert finished.wait(10), "the refresh never finished"
    assert [ch["name"] for ch in app.all_channels] == ["Sports 1"]
    assert app.playlist_epg_by_source == {url: ["https://example.invalid/guide.xml"]}
    assert app.epg_sources == ["https://example.invalid/guide.xml"]
    assert spoken == ["Playlist refresh failed: Sports"]

    if kind == "parse-error":
        local.write_text("#EXTM3U\n#EXTINF:-1,New station\nhttps://example.invalid/2\n", encoding="utf-8")
        app._parse_m3u_return = parse
        app._announce_playlists_refreshed = "Playlist refreshed: Sports"
        finished.clear()
        app.start_playlist_load()
        assert finished.wait(10)
        assert [ch["name"] for ch in app.all_channels] == ["New station"]
        assert app.playlist_epg_by_source == {url: []}
        assert app.epg_sources == []


def _bind_playlist_cache(app, cache, source):
    for name in ("_read_cached_playlist_file", "_apply_cached_provider_meta", "_playlist_text_hash",
                 "_parse_m3u_return", "_extract_stream_id", "_load_cached_playlist", "_store_cached_playlist"):
        setattr(app, name, types.MethodType(getattr(main.IPTVClient, name), app))
    app._parsed_cache_path_for_key = lambda key: str(cache) if key == source else ""
    app._store_cached_playlist_async = app._store_cached_playlist


@pytest.mark.parametrize("kind", ["stalker", "xtream"])
def test_provider_guide_survives_failure_and_can_be_replaced_or_removed(monkeypatch, kind):
    a = {"id": "a", "type": kind, "base_url": "https://a.example.invalid"}
    b = {"id": "b", "type": kind, "base_url": "https://b.example.invalid"}
    app = _refresh_app([a, b])
    guides = {"a": ["https://a.example.invalid/tv.xml"], "b": ["https://b.example.invalid/tv.xml"]}
    offline = set()

    class Provider:
        def __init__(self, config):
            self.key = config.provider_id

        def fetch_playlist(self):
            if self.key in offline:
                raise OSError("temporarily offline")
            return f"#EXTM3U\n#EXTINF:-1,{self.key}\nhttps://local.invalid/{self.key}\n"

        def epg_urls(self):
            return guides[self.key]

        def fetch_channels(self):
            return app._parse_m3u_return(self.fetch_playlist()), self.epg_urls()

    monkeypatch.setattr(main, "StalkerPortalClient" if kind == "stalker" else "XtreamCodesClient", Provider)
    monkeypatch.setattr(main.wx, "CallAfter", lambda f, *args, **kwargs: f(*args, **kwargs))
    _bind_playlist_cache(app, None, None)
    app.reload_epg_sources = types.MethodType(main.IPTVClient.reload_epg_sources, app)
    app._do_playlist_refresh = types.MethodType(main.IPTVClient._do_playlist_refresh, app)
    app._cancel_epg_autostart_timer = lambda: None
    app.start_playlist_load = types.MethodType(main.IPTVClient.start_playlist_load, app)
    finished = threading.Event()
    app._schedule_auto_update_check = finished.set

    def refresh(only=None):
        finished.clear()
        app.start_playlist_load(only=only)
        assert finished.wait(5)

    refresh()
    client_a = app.provider_clients["a"]
    old_a = list(guides["a"])
    offline.add("a")
    guides["b"] = ["https://b.example.invalid/new.xml"]
    refresh()
    assert app.provider_clients["a"] is client_a
    assert {ch["name"] for ch in app.all_channels} == {"a", "b"}
    assert app.epg_sources == old_a + guides["b"]

    guides["b"] = []
    refresh(only=[b])
    assert app.epg_sources == old_a
    assert app.provider_epg_by_source == {"a": old_a, "b": []}

    app.config["playlists"] = [dict(a, auto_epg=False), b]
    refresh(only=app.config["playlists"][:1])
    assert app.epg_sources == []
    assert "a" not in app.provider_epg_by_source


@pytest.mark.parametrize("cache_kind", ["stale", "broken-row", "broken-field", "unchanged"])
def test_full_refresh_replaces_the_preview_and_recovers_invalid_caches(tmp_path, monkeypatch, cache_kind):
    source = tmp_path / "channels.m3u"
    text = ("#EXTM3U\n#EXTINF:-1 group-title=\"New\",Retained\nhttps://local.invalid/1\n"
            "#EXTINF:-1 group-title=\"New\",Added\nhttps://local.invalid/3\n")
    source.write_text(text, encoding="utf-8")
    other = tmp_path / "other.m3u"
    other.write_text("#EXTM3U\n#EXTINF:-1,Other\nhttps://local.invalid/4\n", encoding="utf-8")
    cache = tmp_path / "parsed.json"
    app = _refresh_app([str(source), str(other)])
    _bind_playlist_cache(app, cache, f"file:{source}")
    cached = [{"name": "Retained", "url": "https://local.invalid/1", "group": "Old"},
              {"name": "Removed", "url": "https://local.invalid/2", "group": "Old"}]
    if cache_kind == "unchanged":
        cached = app._parse_m3u_return(text)
    if cache_kind == "broken-row":
        cached.append(None)
    if cache_kind == "broken-field":
        cached[0]["group"] = []
    stamp = "old" if cache_kind == "stale" else app._playlist_text_hash(text)
    cache.write_text(json.dumps({"hash": stamp, "channels": cached}), encoding="utf-8")
    snapshots = []
    app._refresh_group_ui = lambda: snapshots.append({ch["name"]: ch.get("group") for ch in app.all_channels})
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args, **kwargs: fn(*args, **kwargs))

    main.IPTVClient._do_playlist_refresh(app, 1)

    if cache_kind == "stale":
        assert snapshots[0] == {"Retained": "Old", "Removed": "Old"}
    assert len(snapshots) == (2 if cache_kind in {"stale", "unchanged"} else 1)
    assert snapshots[-1] == {"Retained": "New", "Added": "New", "Other": ""}
    assert {ch["name"] for ch in json.loads(cache.read_text())["channels"]} == {"Retained", "Added"}


def test_full_refresh_keeps_valid_cache_on_startup_when_source_is_offline(tmp_path, monkeypatch):
    url = "https://local.invalid/channels.m3u"
    cache = tmp_path / "parsed.json"
    cache.write_text(json.dumps({"hash": "old", "channels": [{"name": "Cached", "url": url}]}))
    app = _refresh_app([url])
    _bind_playlist_cache(app, cache, url)
    monkeypatch.setattr(main, "get_cache_path_for_url", lambda path: str(tmp_path / "raw.m3u"))
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args, **kwargs: fn(*args, **kwargs))

    def offline(*args, **kwargs):
        raise OSError("the source is offline")

    monkeypatch.setattr(main.urllib.request, "urlopen", offline)
    main.IPTVClient._do_playlist_refresh(app, 1)

    assert [ch["name"] for ch in app.all_channels] == ["Cached"]
    assert app.spoken == ["Playlist refresh failed: Sports"]


class _FakeGroupList:
    def __init__(self):
        self.items = []

    def Freeze(self):
        pass

    def Thaw(self):
        pass

    def Clear(self):
        self.items = []

    def Append(self, item):
        self.items.append(item)

    def SetSelection(self, _index):
        pass


def test_the_categories_say_the_playlist_is_loading():
    """A search during the load replaced "Loading playlists..." with
    "No channels found."

    The app's own log shows three minutes and twenty seconds of it on the
    first run of the installed build, on a 257,000-channel playlist: the user
    was told the app had no channels while it was still fetching them.
    """
    import main

    group_list = _FakeGroupList()
    client = types.SimpleNamespace(
        group_list=group_list,
        channel_list=types.SimpleNamespace(Clear=lambda: None),
        scoped_all_channels=lambda: [],
        scoped_channels_by_group=lambda: {},
        _group_keys=[],
        _playlist_loading=True,
        _maybe_autostart_epg_import=lambda: None,
    )

    main.IPTVClient._refresh_group_ui(client)

    assert group_list.items == ["Loading playlists..."], group_list.items


def test_the_categories_say_when_there_is_nothing_to_show():
    """When the load is over and there is nothing, the app says so."""
    import main

    group_list = _FakeGroupList()
    client = types.SimpleNamespace(
        group_list=group_list,
        channel_list=types.SimpleNamespace(Clear=lambda: None),
        scoped_all_channels=lambda: [],
        scoped_channels_by_group=lambda: {},
        _group_keys=[],
        _playlist_loading=False,
        _maybe_autostart_epg_import=lambda: None,
    )

    main.IPTVClient._refresh_group_ui(client)

    assert group_list.items == ["No channels found."], group_list.items

def test_the_parsed_cache_is_written_off_the_load_path():
    """Writing the cache is seconds on a big playlist.

    It ran inside the load worker, before the channel list was applied, so the
    list appeared ten seconds late: 43 MB of JSON for 257,000 channels.
    """
    import main

    names = []
    client = types.SimpleNamespace()
    client._store_cached_playlist = (
        lambda *args, **kwargs: names.append(threading.current_thread().name))

    main.IPTVClient._store_cached_playlist_async(client, "p", "h", [])

    deadline = time.time() + 5
    while not names and time.time() < deadline:
        time.sleep(0.02)
    assert names == ["playlist-cache-write"], names


def test_the_playlist_cache_is_written_by_one_writer_at_a_time():
    """Two loads can write the same cache.

    One truncating the other's file would publish a broken cache, so the
    writes are serialised.
    """
    import inspect

    import main

    source = inspect.getsource(main.IPTVClient._store_cached_playlist)
    assert "_PLAYLIST_CACHE_WRITE_LOCK" in source


def test_stalker_refresh_preserves_same_name_channels_and_normalizes_genres(monkeypatch, tmp_path):
    import providers

    source = {"type": "stalker", "id": "p1", "base_url": "https://portal.example.invalid"}
    rows = [
        {"name": "News", "id": 11, "cmd": "auto http://media.invalid/11", "tv_genre_title": "Named"},
        {"name": "News", "id": 22, "cmd": "auto http://media.invalid/22", "tv_genre_id": 7},
        {"name": "News", "cmd": "auto http://media.invalid/33", "tv_genre_id": "7"},
        {"name": "News", "cmd": "auto http://media.invalid/44", "tv_genre_id": 7},
    ]
    app = _refresh_app([source])
    cache = tmp_path / "portal.json"
    _bind_playlist_cache(app, cache, "provider:p1")
    cfg = providers.StalkerPortalConfig(base_url=source["base_url"], mac="00:00:00:00:00:00",
                                        provider_id=source["id"])
    calls = []

    def portal_call(_client, params, **_kwargs):
        if params["action"] == "get_all_channels":
            return {"js": {"data": rows + [dict(rows[0], id="11"), rows[-1]]}}
        calls.append(params["cmd"])
        return {"js": {"cmd": params["cmd"]}}

    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: fn(*a, **k))
    monkeypatch.setattr(providers.StalkerPortalClient, "_ensure_token", lambda self: None)
    monkeypatch.setattr(providers.StalkerPortalClient, "_portal_call", portal_call)
    cached, _ = providers.StalkerPortalClient(cfg).fetch_channels()
    cache.write_text(json.dumps({"hash": "old", "channels": cached}), encoding="utf-8")
    published = []
    app._refresh_group_ui = lambda: published.append((list(app.all_channels), dict(app.channels_by_group)))

    main.IPTVClient._do_playlist_refresh(app, 1)
    assert len(published) == 2  # cache prefill and fetched playlist
    for channels, groups in published:
        assert [channel["provider-data"]["id"] for channel in channels] == [11, 22, None, None]
        assert [len(groups[group]) for group in sorted(groups)] == [3, 1]
    client = app.provider_clients["p1"]
    for row, channel in zip(rows, app.all_channels):
        assert client.resolve_stream(channel["provider-data"]) == row["cmd"].removeprefix("auto ")
    assert calls == [row["cmd"] for row in rows]

    # A failed refresh can still expose channels loaded by an older build.
    previous = [dict(app.all_channels[0]), dict(app.all_channels[1], group=7)]
    def offline(*_args):
        raise providers.ProviderError("offline")
    monkeypatch.setattr(providers.StalkerPortalClient, "_portal_call", offline)
    main.IPTVClient._do_playlist_refresh(app, 1, only=[source],
                                         keep=(previous, app.provider_clients, {}, {}))
    assert sorted(app.channels_by_group) == ["7", "Named"]
    assert app.all_channels[1]["group"] == "7"
