"""Accessible multi-band equalizer settings (wx-free).

One settings value drives the built-in player's libVLC
equalizer here and, in the Rust edition, both its libVLC and
MPV engines. The band frequencies are libVLC's ten, the
presets are defined once in each edition with identical
curves, and both editions persist the identical config object
under ``equalizer``, so a curve means the same thing wherever
it is played. Gains are whole decibels in the UI (a slider
step a screen reader can announce exactly), clamped to
libVLC's -20..=+20 dB range. Disabled by default: a fresh
install sounds exactly as it did before this feature.
"""
import math
from typing import Dict, Tuple

from i18n import N_

CONFIG_KEY = "equalizer"
BAND_FREQUENCIES_HZ: Tuple[int, ...] = (
    60, 170, 310, 600, 1000, 3000, 6000, 12000, 14000, 16000)
MIN_GAIN_DB = -20.0
MAX_GAIN_DB = 20.0
CUSTOM_PRESET = N_("Custom")

# (name, preamp dB, ten band gains dB), in dialog order.
# "Custom" is not a preset: it is what the settings call
# themselves after a slider moves away from every curve here.
PRESETS: Tuple[Tuple[str, float, Tuple[float, ...]], ...] = (
    (N_("Flat"), 0.0, (0.0,) * 10),
    (N_("Bass boost"), -2.0, (6.0, 5.0, 4.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)),
    (N_("Treble boost"), -2.0, (0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 2.0, 4.0, 5.0, 6.0)),
    (N_("Vocal clarity"), 0.0, (-2.0, -1.0, 0.0, 2.0, 4.0, 4.0, 3.0, 1.0, 0.0, -1.0)),
    (N_("Classical"), 0.0, (4.0, 3.0, 2.0, 1.0, 0.0, 0.0, 1.0, 2.0, 3.0, 4.0)),
    (N_("Rock"), -1.0, (5.0, 4.0, 2.0, 0.0, -1.0, 1.0, 3.0, 4.0, 4.0, 5.0)),
    (N_("Pop"), -1.0, (3.0, 2.0, 1.0, 2.0, 3.0, 2.0, 1.0, 2.0, 3.0, 3.0)),
    (N_("Dance"), -2.0, (6.0, 5.0, 3.0, 1.0, 0.0, 1.0, 2.0, 4.0, 4.0, 4.0)),
    (N_("Soft"), 0.0, (2.0, 1.0, 0.0, 0.0, 1.0, 2.0, 2.0, 1.0, 0.0, 0.0)),
    (N_("Headphones"), -1.0, (4.0, 3.0, 2.0, 1.0, 0.0, 1.0, 2.0, 3.0, 3.0, 4.0)),
)


def _clamp_gain(value) -> float:
    """One gain as whole decibels in libVLC's range.

    The UI steps whole decibels, so a fractional stored value
    rounds (half away from zero) instead of leaving the slider
    showing one value and the filter applying another. Booleans
    are not gains, however hand-edited the config is.
    """
    if isinstance(value, bool):
        return 0.0
    try:
        gain = float(value)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(gain):
        return 0.0
    gain = max(MIN_GAIN_DB, min(MAX_GAIN_DB, gain))
    return float(math.floor(gain + 0.5) if gain >= 0
                 else math.ceil(gain - 0.5))


def default_settings() -> Dict[str, object]:
    return {"enabled": False, "preset": "Flat",
            "preamp_db": 0.0, "bands_db": [0.0] * 10}


def normalize(value) -> Dict[str, object]:
    """Coerce a stored config value into safe settings.

    A missing key, a partial object, wrong types and a short
    or long band list all read as defaults for the parts that
    are unusable (missing bands are 0 dB), so a hand-edited
    config cannot crash startup or poison the audio chain.
    """
    settings = default_settings()
    if not isinstance(value, dict):
        return settings
    if isinstance(value.get("enabled"), bool):
        settings["enabled"] = value["enabled"]
    settings["preamp_db"] = _clamp_gain(value.get("preamp_db", 0.0))
    bands = value.get("bands_db")
    if isinstance(bands, (list, tuple)):
        settings["bands_db"] = [
            _clamp_gain(bands[index]) if index < len(bands) else 0.0
            for index in range(10)
        ]
    # The label always follows the curve: a stored name that
    # does not match its gains would announce a preset the
    # sliders do not show.
    settings["preset"] = preset_name(settings)
    return settings


def preset_name(settings: Dict[str, object]) -> str:
    """The matching preset's name, or "Custom"."""
    preamp = _clamp_gain(settings.get("preamp_db", 0.0))
    raw = settings.get("bands_db")
    bands = [_clamp_gain(raw[index])
             if isinstance(raw, (list, tuple)) and index < len(raw)
             else 0.0 for index in range(10)]
    for name, preset_preamp, preset_bands in PRESETS:
        if preamp == preset_preamp and bands == list(preset_bands):
            return name
    return CUSTOM_PRESET


def from_preset(settings: Dict[str, object], index: int) -> Dict[str, object]:
    """Settings for one preset, keeping the enabled flag."""
    name, preamp, bands = PRESETS[index]
    return {"enabled": bool(settings.get("enabled")),
            "preset": name, "preamp_db": preamp,
            "bands_db": list(bands)}


def is_flat(settings: Dict[str, object]) -> bool:
    raw = settings.get("bands_db")
    bands = raw if isinstance(raw, (list, tuple)) else []
    return _clamp_gain(settings.get("preamp_db", 0.0)) == 0.0 and \
        all(_clamp_gain(bands[index]) == 0.0
            for index in range(min(len(bands), 10)))


def is_active(settings: Dict[str, object]) -> bool:
    """Whether an engine should actually insert the filter.

    A flat enabled curve is applied as "no equalizer", so it
    costs nothing and cannot clip.
    """
    return bool(settings.get("enabled")) and not is_flat(settings)


def band_label(frequency_hz: int) -> str:
    """A band's spoken label: "60 Hz", "1 kHz", "16 kHz"."""
    if frequency_hz >= 1000 and frequency_hz % 1000 == 0:
        return f"{frequency_hz // 1000} kHz"
    return f"{frequency_hz} Hz"
