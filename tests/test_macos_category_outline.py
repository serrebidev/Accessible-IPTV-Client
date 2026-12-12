"""Exercise the real Cocoa category control without activating an application window."""

from types import MethodType, SimpleNamespace

import pytest
import wx
import wx.dataview as dv

import main
from channel_widgets import _AccessibleCategoryTree


pytestmark = pytest.mark.skipif(wx.Platform != "__WXMAC__", reason="Cocoa category outline")


class _BackgroundApp(wx.App):
    def OSXIsGUIApplication(self):
        return False


@pytest.fixture
def outline():
    app = wx.GetApp() or _BackgroundApp(redirect=False)
    frame = wx.Frame(None)
    tree = _AccessibleCategoryTree(frame)
    yield tree
    frame.Destroy()
    app.ProcessPendingEvents()


def test_macos_outline_uses_one_read_only_expander_column(outline):
    assert outline.GetColumnCount() == 1
    column = outline.GetColumn(0)
    assert outline.GetExpanderColumn() == column
    renderer = column.GetRenderer()
    assert isinstance(renderer, dv.DataViewIconTextRenderer)
    assert renderer.GetMode() == dv.DATAVIEW_CELL_INERT
    assert outline.GetIndent() == 16


def test_macos_outline_keeps_separate_playlists_and_categories_that_are_also_parents(outline):
    assert isinstance(outline, dv.DataViewTreeCtrl)
    first = ("playlist", "first", "Provider")
    second = ("playlist", "second", "Provider")
    outline.Freeze()
    try:
        # Parent category deliberately arrives before its subcategory.
        outline.Append("News (1)", tree_path=[first, "News"])
        outline.Append("News/Regional (2)", tree_path=[first, "News", "Regional"])
        outline.Append("News (3)", tree_path=[second, "News"])
        outline.SetSelection(1)
    finally:
        outline.Thaw()

    branch, regional, other_news = (outline._index_items[i] for i in range(3))
    assert outline.GetItemParent(regional) == branch
    assert outline.GetItemParent(branch) != outline.GetItemParent(other_news)
    assert outline.GetItemText(branch) == "News (1)"
    assert outline.GetItemText(regional) == "Regional (2)"
    assert outline.GetSelection() == 1
    assert dv.DataViewTreeCtrl.GetSelection(outline) == regional

    outline.SetSelection(0)
    outline.Insert("Favorites (1)", 0)
    assert outline.GetSelection() == 1
    outline.Delete(0)
    assert outline.GetSelection() == 0


def test_macos_outline_arrows_navigate_and_disclose_without_activating(outline):
    outline.Freeze()
    try:
        outline.Append("News (1)", tree_path=["News"])
        outline.Append("News/Regional (2)", tree_path=["News", "Regional"])
        outline.Append("News/Local (3)", tree_path=["News", "Local"])
    finally:
        outline.Thaw()

    activated = []
    frame = SimpleNamespace(group_list=outline, _activate_selected_group=lambda: activated.append(True))
    on_key = MethodType(main.IPTVClient.on_group_key, frame)
    outline.Bind(wx.EVT_CHAR_HOOK, on_key)
    outline.bind_activation(lambda _event: activated.append(True))
    branch, first_child, second_child = (outline._index_items[i] for i in range(3))
    outline.SetSelection(2)

    def press(key):
        event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        event.SetKeyCode(key)
        assert outline.ProcessEvent(event)

    def check_modified_arrow_skips(key):
        event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        event.SetKeyCode(key)
        event.SetControlDown(True)
        event.SetAltDown(True)
        on_key(event)
        assert event.GetSkipped()

    press(wx.WXK_RIGHT)
    assert dv.DataViewTreeCtrl.GetSelection(outline) == second_child
    press(wx.WXK_LEFT)
    assert dv.DataViewTreeCtrl.GetSelection(outline) == branch
    assert outline.GetSelection() == 0
    check_modified_arrow_skips(wx.WXK_LEFT)
    assert outline.IsExpanded(branch)
    press(wx.WXK_LEFT)
    assert not outline.IsExpanded(branch)
    check_modified_arrow_skips(wx.WXK_RIGHT)
    assert not outline.IsExpanded(branch)
    press(wx.WXK_RIGHT)
    assert outline.IsExpanded(branch)
    assert dv.DataViewTreeCtrl.GetSelection(outline) == branch
    press(wx.WXK_RIGHT)
    assert dv.DataViewTreeCtrl.GetSelection(outline) == first_child
    assert outline.GetSelection() == 1
    assert activated == []


def test_macos_outline_activation_and_tab_use_the_highlighted_category(outline):
    outline.Append("News (1)", tree_path=["Provider", "News"])
    activated, focus = [], []
    frame = SimpleNamespace(
        group_list=outline,
        playlist_scope_combo=SimpleNamespace(GetSelection=lambda: 0, SetFocus=lambda: focus.append("scope")),
        channel_list=SimpleNamespace(GetCount=lambda: 1, SetFocus=lambda: focus.append("channels")),
        filter_box=SimpleNamespace(SetFocus=lambda: focus.append("search")),
        on_group_select=lambda: activated.append(outline.GetSelection()),
    )
    frame._activate_selected_group = MethodType(main.IPTVClient._activate_selected_group, frame)
    outline.Bind(wx.EVT_CHAR_HOOK, MethodType(main.IPTVClient.on_group_key, frame))
    outline.bind_activation(MethodType(main.IPTVClient._on_group_activated, frame))

    # Native selection (including accessibility selection) updates the
    # logical index without activating the category.
    leaf = outline._index_items[0]
    outline.Select(leaf)
    assert outline.GetSelection() == 0
    assert activated == []
    outline.ProcessEvent(dv.DataViewEvent(dv.EVT_DATAVIEW_ITEM_ACTIVATED.typeId, outline, leaf))
    assert activated == [0]
    assert focus == ["channels"]

    event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
    event.SetKeyCode(wx.WXK_TAB)
    outline.ProcessEvent(event)
    assert activated == [0, 0]
    assert focus[-1] == "search"
