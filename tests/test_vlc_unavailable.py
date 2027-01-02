"""Issue #143: missing VLC must surface the player-unavailable message.

python-vlc imports fine without libvlc.dll; the library only fails to
load when an instance is created. The probe in _prepare_vlc_runtime and
the guarded fallback in InternalPlayerFrame.__init__ turn that into
InternalPlayerUnavailableError, which the play path shows to the user.
"""
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import internal_player  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_probe(monkeypatch):
    monkeypatch.setattr(internal_player, "_VLC_RUNTIME_PREPARED", False)


def test_missing_libvlc_raises_unavailable(monkeypatch):
    def boom(*args):
        raise OSError("Failed to load libvlc.dll")

    monkeypatch.setattr(internal_player, "vlc",
                        types.SimpleNamespace(Instance=boom))
    with pytest.raises(internal_player.InternalPlayerUnavailableError) as exc:
        internal_player._prepare_vlc_runtime()
    assert "VLC is not installed" in str(exc.value)


def test_empty_instance_raises_unavailable(monkeypatch):
    monkeypatch.setattr(internal_player, "vlc",
                        types.SimpleNamespace(Instance=lambda *a: None))
    with pytest.raises(internal_player.InternalPlayerUnavailableError):
        internal_player._prepare_vlc_runtime()


def test_loadable_libvlc_probes_once(monkeypatch):
    calls = []

    class FakeInstance:
        def release(self):
            calls.append("release")

    def instance(*args):
        calls.append("instance")
        return FakeInstance()

    monkeypatch.setattr(internal_player, "vlc",
                        types.SimpleNamespace(Instance=instance))
    internal_player._prepare_vlc_runtime()
    internal_player._prepare_vlc_runtime()
    assert calls == ["instance", "release"]
    assert internal_player._VLC_RUNTIME_PREPARED is True
