"""Tests for the accessible multi-band equalizer settings and apply path."""
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import equalizer  # noqa: E402
import internal_player  # noqa: E402
import options  # noqa: E402


def test_default_is_disabled_and_flat():
    settings = equalizer.normalize(None)
    assert settings == equalizer.default_settings()
    assert not equalizer.is_active(settings)


def test_config_round_trip_preserves_the_curve():
    settings = equalizer.from_preset(equalizer.default_settings(), 5)
    settings["enabled"] = True
    assert equalizer.normalize(settings) == settings
    assert settings["preset"] == "Rock"


def test_malformed_config_reads_as_safe_defaults():
    settings = equalizer.normalize(
        {"enabled": True, "preset": "loud", "preamp_db": "x",
         "bands_db": [30, "loud", -5]})
    assert settings["enabled"] is True
    assert settings["preamp_db"] == 0.0
    assert settings["bands_db"][0] == equalizer.MAX_GAIN_DB
    assert settings["bands_db"][1] == 0.0
    assert settings["bands_db"][2] == -5.0
    assert settings["bands_db"][9] == 0.0
    assert settings["preset"] == equalizer.CUSTOM_PRESET


def test_preset_name_follows_the_curve():
    settings = equalizer.from_preset(equalizer.default_settings(), 1)
    assert equalizer.preset_name(settings) == "Bass boost"
    settings["bands_db"][0] += 1.0
    assert equalizer.preset_name(settings) == equalizer.CUSTOM_PRESET


def test_options_normalize_clamps_the_saved_curve():
    cfg = {"equalizer": {"enabled": True, "bands_db": [99] * 12}}
    options.normalize_channel_and_audio_settings(cfg)
    assert cfg["equalizer"]["bands_db"] == [20.0] * 10


def test_band_labels_are_spoken_friendly():
    assert equalizer.band_label(60) == "60 Hz"
    assert equalizer.band_label(1000) == "1 kHz"
    assert equalizer.band_label(16000) == "16 kHz"


class _FakeEqualizer:
    def __init__(self):
        self.preamp = None
        self.bands = {}

    def set_preamp(self, value):
        self.preamp = value
        return 0

    def set_amp_at_index(self, value, index):
        self.bands[index] = value
        return 0


def _frame(monkeypatch, set_equalizer):
    monkeypatch.setattr(internal_player, "vlc",
                        types.SimpleNamespace(AudioEqualizer=_FakeEqualizer))
    return types.SimpleNamespace(
        player=types.SimpleNamespace(set_equalizer=set_equalizer),
        _equalizer_obj=None)


def test_apply_sets_preamp_and_bands_on_the_player(monkeypatch):
    applied = []
    frame = _frame(monkeypatch, lambda eq: applied.append(eq) or 0)
    settings = equalizer.from_preset(equalizer.default_settings(), 1)
    settings["enabled"] = True
    assert internal_player.InternalPlayerFrame._apply_equalizer(
        frame, settings) is True
    assert applied[0].preamp == -2.0
    assert applied[0].bands[0] == 6.0
    assert frame._equalizer_obj is applied[0]


def test_apply_detaches_when_disabled_or_flat(monkeypatch):
    applied = []
    frame = _frame(monkeypatch, lambda eq: applied.append(eq) or 0)
    frame._equalizer_obj = object()
    assert internal_player.InternalPlayerFrame._apply_equalizer(
        frame, equalizer.default_settings()) is True
    assert applied == [None]
    assert frame._equalizer_obj is None


def test_apply_reports_refusal_instead_of_claiming_success(monkeypatch):
    frame = _frame(monkeypatch, lambda eq: -1)
    settings = equalizer.from_preset(equalizer.default_settings(), 1)
    settings["enabled"] = True
    assert internal_player.InternalPlayerFrame._apply_equalizer(
        frame, settings) is False


def test_fractional_and_bool_gains_normalize_to_whole_decibels():
    settings = equalizer.normalize(
        {"enabled": True, "preamp_db": 2.5,
         "bands_db": [-2.5, True, 0.4, 0.5]})
    assert settings["preamp_db"] == 3.0
    assert settings["bands_db"][:4] == [-3.0, 0.0, 0.0, 1.0]


def test_preset_label_always_follows_the_curve():
    settings = equalizer.normalize(
        {"enabled": True, "preset": "Rock", "preamp_db": 0,
         "bands_db": [0] * 10})
    assert settings["preset"] == "Flat"


def test_detach_refusal_is_reported_and_keeps_the_handle(monkeypatch):
    frame = _frame(monkeypatch, lambda eq: -1)
    handle = object()
    frame._equalizer_obj = handle
    assert internal_player.InternalPlayerFrame._apply_equalizer(
        frame, equalizer.default_settings()) is False
    assert frame._equalizer_obj is handle


def test_announcement_states_refusal_and_save_failure():
    frame = types.SimpleNamespace()
    settings = equalizer.from_preset(equalizer.default_settings(), 1)
    settings["enabled"] = True
    text = internal_player.InternalPlayerFrame._equalizer_announcement(
        frame, settings, applied=False, saved=False)
    assert "could not apply" in text
    assert "could not be saved" in text
