"""Tests for the screen-reader announcement helper (live_announce.py).

The module needs a real wx window, so these tests are GUI tests: they build a
frame, put it in front, and check that the announcement reaches the control the
reader looks at.
"""
import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

wx = pytest.importorskip("wx")  # noqa: E402

import live_announce  # noqa: E402


@pytest.fixture(scope="module")
def wx_app():
    try:
        app = wx.App()
    except Exception as exc:  # pragma: no cover - headless CI without a display
        pytest.skip(f"no usable display for wxPython: {exc}")
    yield app


@pytest.fixture
def window(wx_app, monkeypatch):
    frame = wx.Frame(None, title="announce host")
    frame.Show()
    wx_app.Yield()
    # Xvfb need not have a window manager to assign a foreground window.
    monkeypatch.setattr(wx, "GetActiveWindow", lambda: frame)
    # These tests cover the original wx event path on any available toolkit.
    if sys.platform == "darwin":
        monkeypatch.setattr(live_announce, "sys", SimpleNamespace(platform="linux"))
    yield frame
    frame.Destroy()
    wx_app.Yield()


def test_the_text_is_put_on_a_hidden_label_in_the_front_window(window):
    live_announce.speak("Channel changed")
    label = getattr(window, "_live_announcer", None)
    assert label is not None
    assert label.GetLabel() == "Channel changed"


def test_nothing_is_announced_without_text(window):
    live_announce.speak("")
    assert getattr(window, "_live_announcer", None) is None


def test_the_announcement_targets_a_real_control(window):
    """A live-region event needs a window handle, so the control must exist."""
    live_announce.speak("Channel changed")
    label = getattr(window, "_live_announcer", None)
    assert label is not None
    assert label.GetHandle() != 0


@pytest.fixture
def mac_announcements(monkeypatch):
    window = SimpleNamespace(IsActive=lambda: True)
    spoken = []
    bridge = SimpleNamespace(is_active=lambda: True, announce=spoken.append)
    monkeypatch.setattr(live_announce, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(wx, "IsMainThread", lambda: True)
    monkeypatch.setattr(wx, "GetActiveWindow", lambda: None)  # Actual behavior on Cocoa.
    monkeypatch.setattr(wx, "GetTopLevelParent", lambda control: control.window)
    monkeypatch.setattr(live_announce, "_mac_accessibility", lambda: bridge)
    return window, spoken, bridge


def test_macos_speaks_text_and_status_from_the_active_window(mac_announcements):
    window, spoken, _bridge = mac_announcements
    live_announce.speak("Zażółć gęślą jaźń")
    live_announce.notify(SimpleNamespace(window=window, GetLabel=lambda: "Playing"))
    live_announce.notify(SimpleNamespace(window=SimpleNamespace(IsActive=lambda: False),
                                         GetLabel=lambda: "Other window"))
    live_announce.speak("")
    assert spoken == ["Zażółć gęślą jaźń", "Playing"]


@pytest.mark.parametrize("guard", ["main_thread", "foreground"])
def test_macos_announces_only_in_the_foreground_on_the_gui_thread(
        mac_announcements, monkeypatch, guard):
    window, spoken, bridge = mac_announcements
    if guard == "main_thread":
        monkeypatch.setattr(wx, "IsMainThread", lambda: False)
    else:
        bridge.is_active = lambda: False
    live_announce.speak("Channel changed")
    live_announce.notify(SimpleNamespace(window=window, GetLabel=lambda: "Playing"))
    assert spoken == []


def test_macos_app_can_announce_when_a_native_dialog_has_focus(mac_announcements):
    _window, spoken, _bridge = mac_announcements
    live_announce.speak("Dialog status")
    live_announce.notify(SimpleNamespace(window=None, GetLabel=lambda: "Detached control"))
    assert spoken == ["Dialog status"]
