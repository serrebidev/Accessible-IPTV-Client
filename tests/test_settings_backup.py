import base64
import json

import pytest

import settings_backup


def test_encrypted_backup_round_trip_and_wrong_password(tmp_path):
    path = tmp_path / "settings.aiptv"
    config = {"playlists": [{"url": "https://user:secret@example.test/list"}],
              "epgs": [], "favorites": ["BBC"]}
    settings_backup.export_settings(str(path), config, "long secret phrase")
    assert b"secret@example" not in path.read_bytes()
    assert settings_backup.import_settings(str(path), "long secret phrase") == config
    with pytest.raises(ValueError, match="Wrong password"):
        settings_backup.import_settings(str(path), "wrong")


def test_a_damaged_backup_says_so_in_the_app_s_own_words(tmp_path):
    """The parser's own message tells the user nothing about what to do.

    The import box shows the error, so it has to be one of the app's
    messages, not "Expecting value: line 1 column 1 (char 0)".
    """
    not_json = tmp_path / "broken.aiptv"
    not_json.write_text("this is not json at all", encoding="utf-8")
    with pytest.raises(ValueError, match="Not an Accessible IPTV settings backup"):
        settings_backup.import_settings(str(not_json), "long secret phrase")

    # A backup whose contents are damaged, not its wrapper.
    path = tmp_path / "settings.aiptv"
    config = {"playlists": [], "epgs": []}
    settings_backup.export_settings(str(path), config, "long secret phrase")
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["data"] = base64.b64encode(b"not the encrypted settings").decode("ascii")
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="Wrong password or damaged backup"):
        settings_backup.import_settings(str(path), "long secret phrase")



def test_legacy_export_checks_the_encrypted_file_size_before_replacement(tmp_path, monkeypatch):
    path = tmp_path / "settings.aiptv"
    monkeypatch.setattr(settings_backup, "_MAX_BACKUP_BYTES", 512)
    config = {"playlists": [], "epgs": []}
    settings_backup.export_settings(str(path), config, "secret")
    original = path.read_bytes()
    oversized = {"playlists": ["x" * 380], "epgs": []}

    with pytest.raises(ValueError, match="too large"):
        settings_backup.export_settings(str(path), oversized, "secret")

    assert path.read_bytes() == original
    assert settings_backup.import_settings(str(path), "secret") == config
    assert list(tmp_path.iterdir()) == [path]


def test_concurrent_legacy_exports_use_independent_temporary_files(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    path = tmp_path / "settings.aiptv"
    configs = [{"playlists": [name], "epgs": []} for name in ("first", "second")]
    both_ready = Barrier(2, timeout=10)
    atomic_replace = settings_backup.os.replace
    started = set()

    def replace_together(temporary, destination):
        if temporary not in started:  # a retry after a locked destination goes alone
            started.add(temporary)
            both_ready.wait()
        atomic_replace(temporary, destination)

    monkeypatch.setattr(settings_backup.os, "replace", replace_together)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(settings_backup.export_settings, str(path), cfg, "secret")
                   for cfg in configs]
        for result in results:
            result.result(timeout=12)

    assert settings_backup.import_settings(str(path), "secret") in configs
    assert list(tmp_path.iterdir()) == [path]


def test_failed_legacy_backup_replacement_keeps_existing_backup(tmp_path, monkeypatch):
    path = tmp_path / "settings.aiptv"
    config = {"playlists": ["first"], "epgs": []}
    settings_backup.export_settings(str(path), config, "secret")
    original = path.read_bytes()

    def locked(_temporary, _destination):
        raise PermissionError("destination is locked")

    monkeypatch.setattr(settings_backup.os, "replace", locked)
    with pytest.raises(PermissionError, match="destination is locked"):
        settings_backup.export_settings(str(path), {"playlists": ["second"], "epgs": []}, "secret")

    assert path.read_bytes() == original
    assert settings_backup.import_settings(str(path), "secret") == config
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("field", ["salt", "data"])
@pytest.mark.parametrize("value", [None, [], {}])
def test_bad_envelope_field_type_reports_a_damaged_backup(tmp_path, field, value):
    path = tmp_path / "settings.aiptv"
    settings_backup.export_settings(str(path), {"playlists": [], "epgs": []}, "secret")
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope[field] = value
    path.write_text(json.dumps(envelope), encoding="utf-8")

    with pytest.raises(ValueError, match="Wrong password or damaged backup"):
        settings_backup.import_settings(str(path), "secret")
