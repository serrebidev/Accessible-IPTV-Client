"""The Dock restores the app's tray-hidden frame through its normal path."""

from types import SimpleNamespace

import pytest

wx = pytest.importorskip("wx")

from main import _IPTVApp  # noqa: E402


@pytest.mark.parametrize("state, expected", [
    ("in-tray", "restore"),
    ("visible", "native"),
    ("ordinary-hidden", "native"),
    ("closing", "native"),
    ("no-window", "native"),
])
def test_dock_reopen(state, expected, monkeypatch):
    calls = []
    frame = None if state == "no-window" else SimpleNamespace(
        tray_icon=None if state == "ordinary-hidden" else object(),
        IsShown=lambda: state == "visible",
        _closing_application=state == "closing",
        bring_to_front=lambda: calls.append("restore"),
    )
    monkeypatch.setattr(wx.App, "MacReopenApp", lambda app: calls.append("native"), raising=False)
    monkeypatch.setattr(_IPTVApp, "GetTopWindow", lambda app: frame)
    # Allocate the Python wrapper without starting a GUI or touching preferences.
    app = _IPTVApp.__new__(_IPTVApp)
    app.MacReopenApp()
    assert calls == [expected]
