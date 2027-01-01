"""EPG Manager row actions and description refresh on re-import."""
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import playlist  # noqa: E402
from playlist import EPGDatabase  # noqa: E402


@pytest.fixture(scope="module")
def wx_app():
    wx = pytest.importorskip("wx")
    try:
        app = wx.App()
    except Exception as exc:  # pragma: no cover - headless CI without a display
        pytest.skip(f"no usable display for wxPython: {exc}")
    yield app


def _context_menu(dlg, monkeypatch):
    import wx
    entries = []
    monkeypatch.setattr(dlg.lb, "PopupMenu", lambda menu: entries.extend(
        (item.GetItemLabelText(), item.IsEnabled()) for item in menu.GetMenuItems()))
    dlg._on_source_context_menu(types.SimpleNamespace(GetPosition=lambda: wx.DefaultPosition))
    return entries


def test_epg_manager_row_actions_live_in_the_context_menu(wx_app, monkeypatch):
    """Same as the Playlist Manager: no Rename/Delete buttons, all on the row."""
    import wx
    from playlist import EPGManagerDialog
    dlg = EPGManagerDialog(None, ["https://epg.ovh/pltv.xml", "C:\\guides\\local.xml"])
    try:
        assert not hasattr(dlg, "rename_btn")
        assert not hasattr(dlg, "remove_btn")
        labels = [child.GetLabel() for child in dlg.GetChildren()[0].GetChildren()
                  if isinstance(child, wx.Button)]
        assert "Rename" not in labels and "Delete" not in labels
        dlg.lb.SetSelection(0)
        assert _context_menu(dlg, monkeypatch) == [
            ("Copy URL", True), ("Edit...", True), ("Rename", True), ("Delete", True)]
    finally:
        dlg.Destroy()


def test_epg_manager_delete_stays_on_the_list(wx_app):
    from playlist import EPGManagerDialog
    dlg = EPGManagerDialog(None, ["a.xml", "b.xml", "c.xml"])
    try:
        dlg.lb.SetSelection(2)
        dlg.OnRemove(None)
        assert dlg.GetResult() == ["a.xml", "b.xml"]
        assert dlg.lb.GetSelection() == 1
        dlg.lb.SetSelection(0)
        dlg.OnRemove(None)
        assert dlg.GetResult() == ["b.xml"]
        assert dlg.lb.GetSelection() == 0
    finally:
        dlg.Destroy()


def _store(db, description):
    db.insert_programme("TVP 1", "Ojciec Mateusz 35. Miłość na wagę.",
                        "20260910183000", "20260910192500", description)
    db.commit()
    return db.conn.execute(
        "SELECT description FROM programmes WHERE channel_id = 'TVP 1'").fetchall()


def test_a_longer_description_replaces_a_shorter_one(tmp_path):
    """A guide's series blurb gives way to the episode synopsis on re-import."""
    db = EPGDatabase(str(tmp_path / "epg.db"))
    try:
        blurb = "G: serial kryminalny. S35E451."
        synopsis = blurb + " Pełny opis odcinka, dodany później przez nadawcę."
        assert _store(db, blurb) == [(blurb,)]
        assert _store(db, synopsis) == [(synopsis,)]
        # Shorter or empty text never replaces what is already there.
        assert _store(db, "Krótko.") == [(synopsis,)]
        assert _store(db, "") == [(synopsis,)]
    finally:
        db.conn.close()


def test_epg_manager_playlist_guide_checkbox(wx_app):
    from playlist import EPGManagerDialog
    dlg = EPGManagerDialog(None, ["a.xml"])
    try:
        assert dlg.GetUsePlaylistEpg() is True
        dlg.playlist_epg_cb.SetValue(False)
        assert dlg.GetUsePlaylistEpg() is False
    finally:
        dlg.Destroy()
    dlg = EPGManagerDialog(None, ["a.xml"], use_playlist_epg=False)
    try:
        assert dlg.GetUsePlaylistEpg() is False
    finally:
        dlg.Destroy()


def test_the_epg_manager_dialog_is_destroyed_when_the_save_raises(monkeypatch):
    """A dialog that raised used to stay allocated and parent-owned."""
    import main

    destroyed = []

    class _Dialog:
        edited_sources = ()

        def __init__(self, *_args, **_kwargs):
            pass

        def ShowModal(self):
            import wx
            return wx.ID_OK

        def GetResult(self):
            return []

        def GetNames(self):
            return {}

        def GetUsePlaylistEpg(self):
            return True

        def Destroy(self):
            destroyed.append(True)

    def _boom(_config):
        raise OSError("the disk is full")

    monkeypatch.setattr(main, "EPGManagerDialog", _Dialog)
    monkeypatch.setattr(main, "save_config", _boom)
    client = types.SimpleNamespace(config={"epgs": [], "epg_names": {}})

    with pytest.raises(OSError):
        main.IPTVClient.show_epg_manager(client, None)

    assert destroyed, "the dialog was left allocated and parent-owned"


def test_a_guide_keeps_its_time_shift_when_its_address_is_edited(wx_app, monkeypatch):
    import wx
    import main
    from playlist import EPGManagerDialog, source_name_key
    old, new = "https://guide.example/a.xml", "https://guide.example/b.xml"

    class _Entry:
        def __init__(self, *_args, **_kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def ShowModal(self):
            return wx.ID_OK

        def GetValue(self):
            return new

    class _Dialog(EPGManagerDialog):
        def __init__(self, _parent, *args, **kwargs):
            super().__init__(None, *args, **kwargs)

        def ShowModal(self):
            self.lb.SetSelection(0)
            self.OnEdit(None)
            return wx.ID_OK

    monkeypatch.setattr(playlist, "TextEntryDialog", _Entry)
    monkeypatch.setattr(wx, "CallLater", lambda *_args: None)
    monkeypatch.setattr(main, "EPGManagerDialog", _Dialog)
    monkeypatch.setattr(main, "save_config", lambda _config: None)
    client = types.SimpleNamespace(
        config={"epgs": [old], "epg_time_shifts": {source_name_key(old): 60, "other": 30}},
        reload_epg_sources=lambda: None)
    main.IPTVClient.show_epg_manager(client, None)
    assert client.config["epgs"] == [new]
    assert client.config["epg_time_shifts"] == {source_name_key(new): 60, "other": 30}


def test_a_playlist_keeps_its_hidden_categories_when_its_address_is_edited(monkeypatch):
    import wx
    import main
    urls = [f"https://provider.example/{name}.m3u" for name in "abc"]
    scopes = [main._source_scope_id(url) for url in urls]

    class _Dialog:
        edited_sources = [(urls[0], urls[1]), (urls[1], urls[2])]

        def __init__(self, *_args, **_kwargs):
            pass

        def ShowModal(self):
            return wx.ID_OK

        def GetResult(self):
            return [urls[2]]

        def GetNames(self):
            return {}

        def Destroy(self):
            pass

    monkeypatch.setattr(main, "PlaylistManagerDialog", _Dialog)
    monkeypatch.setattr(main, "save_config", lambda _config: None)
    client = types.SimpleNamespace(
        playlist_sources=[urls[0]], playlist_scope=scopes[0],
        config={"hidden_categories": [[scopes[0], "Shopping"], ["account", "News"]]},
        _refresh_playlist_sources=None, _fill_playlist_scope_combo=lambda: None,
        start_playlist_load=lambda: None)
    main.IPTVClient.show_manager(client, None)
    assert client.config["hidden_categories"] == sorted([[scopes[2], "Shopping"], ["account", "News"]])
    assert client.playlist_scope == client.config["playlist_scope"] == scopes[2]
