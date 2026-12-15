"""GUI-free tests for the per-media-type recording preferences (issue #33)."""

import json
import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import options


def test_migrate_wrapper_seeds_audio_pref_from_legacy():
    cfg = {"recording_format": "audio_flac"}
    options.migrate_recording_format_prefs(cfg)
    assert cfg["recording_format_audio"] == "audio_flac"
    assert cfg["recording_format_video"] == "provider_mkv"


def test_migrate_wrapper_seeds_video_pref_from_legacy():
    cfg = {"recording_format": "x264_mp4"}
    options.migrate_recording_format_prefs(cfg)
    assert cfg["recording_format_video"] == "x264_mp4"
    assert cfg["recording_format_audio"] == "audio_mp3_v0"


def test_migrate_wrapper_preserves_independent_prefs():
    cfg = {"recording_format": "provider_mkv",
           "recording_format_audio": "audio_opus",
           "recording_format_video": "x264_mkv"}
    options.migrate_recording_format_prefs(cfg)
    assert cfg["recording_format_audio"] == "audio_opus"
    assert cfg["recording_format_video"] == "x264_mkv"


def test_load_config_migrates_legacy_file(tmp_path, monkeypatch):
    cfg_file = tmp_path / "config.json"
    cfg_file.write_text(json.dumps({"recording_format": "audio_aac_m4a"}),
                        encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates",
                        lambda: [str(cfg_file)])
    cfg = options.load_config()
    assert cfg["recording_format_audio"] == "audio_aac_m4a"
    assert cfg["recording_format_video"] == "provider_mkv"


def test_load_config_preserves_explicit_buffer_settings(tmp_path, monkeypatch):
    cfg_file = tmp_path / "config.json"
    monkeypatch.setattr(options, "get_config_read_candidates",
                        lambda: [str(cfg_file)])
    monkeypatch.setattr(options, "get_config_write_target",
                        lambda: str(cfg_file))
    for stored, expected in ((2.0, 2.0), (4.0, 4.0), (12.0, 12.0), (5.0, 5.0)):
        cfg_file.write_text(json.dumps({"internal_player_buffer_seconds": stored}),
                            encoding="utf-8")
        cfg = options.load_config()
        assert cfg["internal_player_buffer_seconds"] == expected
        options.save_config(cfg)
        assert options.load_config()["internal_player_buffer_seconds"] == expected


def test_missing_buffer_defaults_to_the_live_cushion(tmp_path, monkeypatch):
    cfg_file = tmp_path / "config.json"
    cfg_file.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(cfg_file)])
    cfg = options.load_config()
    # Start stays fast: the player opens on QUICK_START_SECONDS and builds this by slow play.
    assert cfg["internal_player_buffer_seconds"] == 25.0


def test_old_default_maximum_no_longer_caps_live_cushion(tmp_path, monkeypatch):
    cfg_file = tmp_path / "config.json"
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(cfg_file)])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(cfg_file))
    for maximum, expected in ((18.0, 30.0), (12.0, 12.0), (45.0, 45.0)):
        cfg_file.write_text(json.dumps({"internal_player_buffer_seconds": 2.0,
                                        "internal_player_max_buffer_seconds": maximum}), encoding="utf-8")
        cfg = options.load_config()
        assert cfg["internal_player_buffer_seconds"] == 2.0
        assert cfg["internal_player_max_buffer_seconds"] == expected
        options.save_config(cfg)
        assert options.load_config()["internal_player_max_buffer_seconds"] == expected


def test_load_config_keeps_existing_split_prefs(tmp_path, monkeypatch):
    cfg_file = tmp_path / "config.json"
    cfg_file.write_text(json.dumps({
        "recording_format": "provider_mkv",
        "recording_format_audio": "audio_opus",
        "recording_format_video": "x264_mkv",
    }), encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates",
                        lambda: [str(cfg_file)])
    cfg = options.load_config()
    assert cfg["recording_format_audio"] == "audio_opus"
    assert cfg["recording_format_video"] == "x264_mkv"


def test_an_unreadable_config_is_kept_before_it_is_overwritten(tmp_path, monkeypatch):
    """A corrupt config holds the user's playlists and favourites.

    The first save overwrites it, so the unreadable file has to be kept
    before the app moves on to the next candidate location.
    """
    cfg_file = tmp_path / "iptvclient.conf"
    cfg_file.write_text("{ this is not json", encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(cfg_file)])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(tmp_path / "written.conf"))

    options.load_config()

    kept = tmp_path / "iptvclient.conf.corrupt"
    assert kept.exists()
    assert kept.read_text(encoding="utf-8") == "{ this is not json"


def test_a_first_run_opens_with_the_player_that_ships(tmp_path, monkeypatch):
    """The installer bundles libVLC, not VLC: the old default said the player
    could not be found the moment a new user pressed Play."""
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(tmp_path / "none.conf")])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(tmp_path / "written.conf"))
    assert options.load_config()["media_player"] == "Built-in Player"


def test_valid_json_of_the_wrong_shape_is_kept_before_it_is_overwritten(tmp_path, monkeypatch):
    """``[]`` parses, so the old code returned it and the next save replaced
    the user's whole config with defaults."""
    cfg_file = tmp_path / "iptvclient.conf"
    cfg_file.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(cfg_file)])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(tmp_path / "written.conf"))

    cfg = options.load_config()

    assert cfg["media_player"] == "Built-in Player"
    kept = tmp_path / "iptvclient.conf.corrupt"
    assert kept.exists() and kept.read_text(encoding="utf-8") == "[]"


def test_a_relative_recording_folder_does_not_land_in_the_install_directory(tmp_path, monkeypatch):
    """Used literally, "recordings" was relative to wherever the app started."""
    monkeypatch.chdir(tmp_path)
    path = options.get_recordings_dir({"recordings_dir": "recordings"})
    assert os.path.isabs(path)
    assert path == str(tmp_path / "recordings")


def test_a_recording_folder_expands_variables_from_the_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("IPTVCLIENT_TEST_DIR", str(tmp_path))
    pattern = "%IPTVCLIENT_TEST_DIR%" if os.name == "nt" else "$IPTVCLIENT_TEST_DIR"
    path = options.get_recordings_dir({"recordings_dir": pattern + os.sep + "recs"})
    assert path == str(tmp_path / "recs")
    assert os.path.isdir(path)


def test_a_read_only_config_folder_sends_the_cache_to_the_temp_folder(tmp_path, monkeypatch):
    """A read-only config folder must not take every playlist refresh down."""
    import tempfile

    read_only = tmp_path / "readonly"
    read_only.mkdir()
    monkeypatch.setattr(options, "get_user_config_dir", lambda: str(read_only))

    real_makedirs = options.os.makedirs

    def refuse(path, **kwargs):
        if str(path).startswith(str(read_only)):
            raise PermissionError(13, "Permission denied")
        return real_makedirs(path, **kwargs)

    monkeypatch.setattr(options.os, "makedirs", refuse)

    cache_dir = options.get_cache_dir()
    assert cache_dir.startswith(tempfile.gettempdir())


def test_concurrent_saves_do_not_collide(tmp_path, monkeypatch):
    """The GUI thread and the playlist worker both save the config.

    With one fixed temp name they wrote the same file, and the loser failed
    with "being used by another process" - the setting was then silently
    lost, and the user was told the config could not be saved.
    """
    import threading

    target = tmp_path / "iptvclient.conf"
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(target))
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(target)])

    errors = []

    def save(number):
        try:
            for _ in range(20):
                options.save_config({"n": number})
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=save, args=(n,)) for n in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []
    assert json.loads(target.read_text(encoding="utf-8"))["n"] in (0, 1, 2, 3)
    assert not list(tmp_path.glob("*.tmp"))


def test_a_missing_probe_file_does_not_make_the_folder_look_read_only(tmp_path, monkeypatch):
    """Another writer may have removed the probe file already.

    The probe used one fixed name, so two writers (the GUI thread and the
    playlist worker) fought over it and the loser decided the folder was not
    writable - which sent the config to a different folder.
    """
    monkeypatch.setattr(options.os, "remove",
                        lambda path: (_ for _ in ()).throw(FileNotFoundError(path)))
    assert options._is_writable_dir(str(tmp_path)) is True


def test_a_failed_config_write_leaves_no_temp_file(tmp_path, monkeypatch):
    """A config that cannot be serialized must not leave a temp file behind.

    The write failed, so the temp file was junk; one was dropped per failed
    save and the directory filled up with them.
    """
    target = tmp_path / "iptvclient.conf"
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(target))
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(target)])

    options.save_config({"good": 1})
    assert not list(tmp_path.glob("*.tmp"))

    options.save_config({"bad": {1, 2, 3}})  # a set is not JSON

    assert not list(tmp_path.glob("*.tmp")), "the failed write left a temp file"
    assert json.loads(target.read_text(encoding="utf-8")).get("good") == 1, \
        "the failed write must not damage the config that was there"


@pytest.mark.parametrize("bad", [None, True, 42, ["recordings"], {"path": "recordings"}, "bad\0path"])
def test_invalid_recording_folder_uses_default_and_keeps_other_settings(tmp_path, monkeypatch, bad):
    config_path = tmp_path / "iptvclient.conf"
    config_path.write_text(json.dumps({"recordings_dir": bad, "playlists": ["favorite.m3u"]}), encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(config_path)])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(config_path))
    monkeypatch.setattr(options, "_IS_WINDOWS", False)
    monkeypatch.setattr(options.os.path, "expanduser", lambda path: str(tmp_path) if path == "~" else path)

    cfg = options.load_config()
    assert cfg["recordings_dir"] == ""
    assert cfg["playlists"] == ["favorite.m3u"]
    expected = tmp_path / "Videos" / "Accessible IPTV Recordings"
    assert options.get_recordings_dir({"recordings_dir": bad}) == str(expected)
    assert expected.is_dir()
    cfg["recordings_dir"] = bad
    assert options.save_config(cfg)
    assert json.loads(config_path.read_text(encoding="utf-8"))["recordings_dir"] == ""


def test_failed_default_recording_folder_with_null_setting_keeps_original_fallback(monkeypatch):
    def unavailable(*args, **kwargs):
        raise OSError("disk unavailable")

    monkeypatch.setattr(options.os, "makedirs", unavailable)
    fallback = options.recordings_directory_path({})
    assert options.get_recordings_dir({"recordings_dir": None}) == fallback


@pytest.mark.parametrize("value", ["1e309", "-1e309"])
def test_non_finite_announcement_level_preserves_other_configuration(tmp_path, monkeypatch, value):
    path = tmp_path / "config.json"
    playlist_url = "https://example.invalid/list.m3u"
    path.write_text('{"playlists":["' + playlist_url + '"],"announcement_level":' + value + '}',
                    encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(path)])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(path))

    cfg = options.load_config()

    assert cfg["announcement_level"] == 2
    assert cfg["playlists"] == [playlist_url]
    assert not (tmp_path / "config.json.corrupt").exists()
    cfg["announcement_level"] = float(value)
    assert options.save_config(cfg)
    assert options.load_config()["announcement_level"] == 2
    assert options.load_config()["playlists"] == [playlist_url]


@pytest.mark.parametrize("field,bad", [("playlists", 123), ("epgs", 123), ("playlists", "file.m3u"),
                                       ("epgs", {"url": "guide.xml"}), ("epgs", None)])
def test_bad_source_container_keeps_other_settings(tmp_path, monkeypatch, field, bad):
    path = tmp_path / "config.json"
    cfg = {"playlists": ["list.m3u"], "epgs": ["guide.xml"], "favorites": ["station"]}
    cfg[field] = bad
    path.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(path)])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(path))

    saved = options.load_config()

    expected = dict(cfg, **{field: []})
    assert {key: saved[key] for key in expected} == expected
    assert not (tmp_path / "config.json.corrupt").exists()
    assert options.save_config(cfg)
    disk = json.loads(path.read_text(encoding="utf-8"))
    assert {key: disk[key] for key in expected} == expected


def test_source_lists_keep_valid_entries_in_order(tmp_path, monkeypatch):
    path = tmp_path / "config.json"
    provider = {"type": "xtream", "id": "test-provider", "name": "Custom"}
    cfg = {"playlists": ["list.m3u", None, provider, 42, "list2.m3u"],
           "epgs": [False, "guide.xml", {}, "another.xml"]}
    path.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setattr(options, "get_config_read_candidates", lambda: [str(path)])
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(path))
    expected = {"playlists": ["list.m3u", provider, "list2.m3u"],
                "epgs": ["guide.xml", "another.xml"]}

    loaded = options.load_config()

    assert {key: loaded[key] for key in expected} == expected
    assert options.save_config(cfg)
    disk = json.loads(path.read_text(encoding="utf-8"))
    assert {key: disk[key] for key in expected} == expected


def test_atomic_text_write_preserves_previous_cache_on_replace_failure(tmp_path, monkeypatch):
    target = tmp_path / "playlist.m3u"
    target.write_text("old cache", encoding="utf-8")

    monkeypatch.setattr(
        options.os,
        "replace",
        lambda *_args: (_ for _ in ()).throw(OSError("disk error")),
    )

    try:
        options.atomic_write_text(str(target), "new cache")
    except OSError as error:
        assert "disk error" in str(error)
    else:
        raise AssertionError("replace failure must propagate")

    assert target.read_text(encoding="utf-8") == "old cache"
    assert not list(tmp_path.glob(".iptv-write-*.tmp"))


def test_atomic_text_write_replaces_complete_cache(tmp_path):
    target = tmp_path / "playlist.m3u"
    target.write_text("old cache", encoding="utf-8")

    options.atomic_write_text(str(target), "#EXTM3U\nnew")

    assert target.read_text(encoding="utf-8") == "#EXTM3U\nnew"
    assert not list(tmp_path.glob(".iptv-write-*.tmp"))
