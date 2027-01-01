"""Issue #140: labels that stayed in English in every language.

Three causes, three guards:
- the "Uncategorized" fallback was a bare literal at the grouping
  sites, so gettext never saw it (vod.py already translated it);
- the equalizer preset names were passed through _() at display time
  but never extracted, because equalizer.py was not an i18n source
  file and the names were not marked with N_;
- wx.SingleChoiceDialog / wx.TextEntryDialog take their Cancel
  caption from wxWidgets, not the app catalogue, so the app now uses
  its own ChoiceDialog / TextEntryDialog everywhere.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tools"))

import equalizer  # noqa: E402
import i18n  # noqa: E402
import i18n_tools  # noqa: E402

APP_SOURCES = [name for name in os.listdir(REPO)
               if name.endswith(".py") and name != "accessible_tools_ui.py"]


def test_uncategorized_fallback_goes_through_gettext():
    for name in ("main.py", "viewing_tools.py", "viewing_tools_ui.py"):
        source = open(os.path.join(REPO, name), encoding="utf-8").read()
        assert 'or "Uncategorized"' not in source, name
        assert '_("Uncategorized")' in source, name


def test_equalizer_preset_names_are_extracted():
    messages = i18n_tools.extract_messages(i18n_tools.SOURCE_FILES)
    names = [name for name, _preamp, _bands in equalizer.PRESETS]
    names.append(equalizer.CUSTOM_PRESET)
    for name in names:
        assert name in messages, name


def test_equalizer_preset_names_are_translated_in_shipped_catalogues():
    names = [name for name, _preamp, _bands in equalizer.PRESETS]
    names.append(equalizer.CUSTOM_PRESET)
    for code in i18n.SHIPPED_CATALOGS:
        if code == "hu":
            continue  # Hungarian is human-maintained and lags by design.
        path = os.path.join(REPO, "locale", code, "LC_MESSAGES", "iptvclient.po")
        if not os.path.exists(path):
            continue
        entries = {e["msgid"]: e for e in i18n_tools.parse_po(path) if e.get("msgid")}
        for name in names:
            assert entries.get(name, {}).get("msgstr"), f"{code}: {name}"


def test_stock_wx_entry_and_choice_dialogs_are_not_used():
    for name in APP_SOURCES:
        source = open(os.path.join(REPO, name), encoding="utf-8").read()
        assert "wx.SingleChoiceDialog(" not in source, name
        assert "wx.TextEntryDialog(" not in source, name
