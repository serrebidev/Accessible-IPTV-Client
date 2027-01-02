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

Issue #144: the remaining stock dialogs and CreateButtonSizer rows had
the same untranslated Cancel, so the last guard covers them as well.
"""
import ast
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tools"))

import pytest  # noqa: E402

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


# wx dialogs that build their own OK / Cancel row with wxWidgets' captions.
STOCK_DIALOGS = {"SingleChoiceDialog", "MultiChoiceDialog", "TextEntryDialog",
                 "PasswordEntryDialog", "NumberEntryDialog"}
STOCK_BUTTON_ROWS = {"CreateButtonSizer", "CreateSeparatedButtonSizer",
                     "CreateStdDialogButtonSizer"}


def _stock_cancel_lines(source):
    """Lines where a Cancel button would keep wxWidgets' own caption.

    That is any use of a stock entry or choice dialog, and any stock button
    row with a Cancel in a function that never sets ``_("Cancel")`` itself.
    """
    tree = ast.parse(source)
    lines = {node.lineno for node in ast.walk(tree)
             if isinstance(node, ast.Attribute) and node.attr in STOCK_DIALOGS
             and isinstance(node.value, ast.Name) and node.value.id == "wx"}
    for function in ast.walk(tree):
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        calls = [node for node in ast.walk(function) if isinstance(node, ast.Call)]
        if any(isinstance(call.func, ast.Name) and call.func.id == "_" and call.args
               and isinstance(call.args[0], ast.Constant) and call.args[0].value == "Cancel"
               for call in calls):
            continue
        lines.update(
            call.lineno for call in calls
            if isinstance(call.func, ast.Attribute) and call.func.attr in STOCK_BUTTON_ROWS
            and any(isinstance(node, ast.Attribute) and node.attr == "CANCEL"
                    for arg in call.args for node in ast.walk(arg)))
    return sorted(lines)


@pytest.mark.parametrize("name", sorted(
    name for name in os.listdir(REPO) if name.endswith(".py")))
def test_no_dialog_keeps_the_stock_cancel_caption(name):
    with open(os.path.join(REPO, name), encoding="utf-8") as handle:
        offenders = _stock_cancel_lines(handle.read())
    assert not offenders, (
        f"{name}: Cancel stays in English on line(s) {offenders}; use the dialogs "
        f"and standard_buttons() in accessible_tools_ui.py")


@pytest.mark.parametrize("source, found", [
    ("def f():\n    wx.NumberEntryDialog(None, '', '', '', 0, 0, 1)", [2]),
    ("def f(d):\n    d.CreateButtonSizer(wx.OK | wx.CANCEL)", [2]),
    ("def f(d):\n    d.CreateButtonSizer(wx.OK)", []),
    ("def f(d):\n    d.CreateButtonSizer(wx.CANCEL)\n    b.SetLabel(_('Cancel'))", []),
    ("def f():\n    NumberEntryDialog(None, '', '', '', 0, 0, 1)", []),
])
def test_the_stock_cancel_guard_sees_each_form(source, found):
    assert _stock_cancel_lines(source) == found


def test_number_and_multi_choice_dialogs_translate_cancel_and_return_values(monkeypatch):
    wx = pytest.importorskip("wx")
    import accessible_tools_ui as ui

    monkeypatch.setattr(ui, "_", lambda text: {"Cancel": "Скасувати"}.get(text, text))
    app = wx.App.Get() or wx.App()
    frame = wx.Frame(None)
    try:
        number = ui.NumberEntryDialog(frame, "How long?", "Minutes:", "Timer", 5, 0, 30)
        days = ui.MultiChoiceDialog(frame, "Choose days:", "Repeat", ["Mon", "Tue", "Wed"])
        for dialog in (number, days):
            assert dialog.FindWindowById(wx.ID_CANCEL).GetLabel() == "Скасувати"
        assert number.GetValue() == 5
        assert (number.number.GetMin(), number.number.GetMax()) == (0, 30)
        # The field takes its spoken name from the text created just before it.
        children = list(number.GetChildren())
        assert children[children.index(number.number) - 1].GetLabel() == "Minutes:"
        assert days.GetSelections() == []
        days.SetSelections([0, 2])
        assert days.GetSelections() == [0, 2]
    finally:
        frame.Destroy()
        app.Yield()


def test_rewind_live_tv_opens_its_dialog(monkeypatch):
    """The unpacked buffer position used to shadow ``_``, so this never opened."""
    pytest.importorskip("wx")
    from types import SimpleNamespace
    import client_timeshift

    opened = []

    class Dialog:
        def __init__(self, _parent, *args):
            opened.append(args)

        def ShowModal(self):
            return client_timeshift.wx.ID_OK

        def GetValue(self):
            return 30

        def Destroy(self):
            pass

    monkeypatch.setattr(client_timeshift, "NumberEntryDialog", Dialog)
    monkeypatch.setattr(client_timeshift.user_guide, "set_help_topic", lambda *args: None)
    rows = [SimpleNamespace(start=0.0), SimpleNamespace(start=90.0)]
    jumps = []
    owner = SimpleNamespace(_internal_player_frame=None, _jump_live_buffer=jumps.append,
                            _buffer_position=lambda: ({"position": 90.0}, rows, 90.0))
    client_timeshift.LiveBufferMixin._seek_live_buffer(owner)
    assert opened[0][-3:] == (0, 0, 90)
    assert jumps == [30]
