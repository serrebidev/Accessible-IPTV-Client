"""wx controls shared by the main window and the programme dialogs.

Imported by main.py and dialogs_misc.py; nothing here imports either, so the
main frame keeps owning their state.
"""
import logging
import re
from typing import Dict, List, Optional, Tuple

import wx

from i18n import gettext as _

LOG = logging.getLogger("EPG.ui")

_USE_MAC_OUTLINE = wx.Platform == "__WXMAC__"
if _USE_MAC_OUTLINE:
    import wx.dataview as dv

    _CategoryTreeControl = dv.DataViewTreeCtrl
    _CATEGORY_TREE_STYLE = dv.DV_SINGLE | dv.DV_NO_HEADER
    _CATEGORY_SELECTION_EVENT = dv.EVT_DATAVIEW_SELECTION_CHANGED
    _CATEGORY_ACTIVATION_EVENT = dv.EVT_DATAVIEW_ITEM_ACTIVATED
else:
    _CategoryTreeControl = wx.TreeCtrl
    _CATEGORY_TREE_STYLE = wx.TR_HIDE_ROOT | wx.TR_HAS_BUTTONS | wx.TR_LINES_AT_ROOT | wx.TR_SINGLE
    _CATEGORY_SELECTION_EVENT = wx.EVT_TREE_SEL_CHANGED
    _CATEGORY_ACTIVATION_EVENT = wx.EVT_TREE_ITEM_ACTIVATED


class _AccessibleCategoryTree(_CategoryTreeControl):
    """Screen-reader accessible tree with ListBox-compatible helpers.

    The surrounding application stores category selection as a stable integer
    into ``_group_keys``.  Keeping that small compatibility layer lets us use
    the native tree's hierarchy and actions with MSAA/UIA on Windows and
    the native AppKit outline on macOS.
    """

    _COUNT_SUFFIX = re.compile(r" \(\d+\)$")

    def __init__(self, parent):
        super().__init__(parent, style=_CATEGORY_TREE_STYLE)
        self.SetName(_("Categories"))
        if _USE_MAC_OUTLINE:
            # Use a read-only column for tree labels. DataViewTreeCtrl starts
            # with editable text cells, which Cocoa exposes as text fields.
            old_column = self.GetColumn(0)
            column = self.AppendIconTextColumn("", 0, mode=dv.DATAVIEW_CELL_INERT,
                                               width=old_column.GetWidth())
            self.SetExpanderColumn(column)
            self.DeleteColumn(old_column)
            self.SetIndent(16)
        if hasattr(self, "SetAccessibleName"):
            self.SetAccessibleName(_("Category tree") if _USE_MAC_OUTLINE else _("Categories"))
        self._labels: List[str] = []
        # An optional display path keeps a category's identity separate from
        # its position. In particular, two playlists may both have a "News"
        # category, but they must remain separate branches in All playlists.
        self._paths: Dict[int, List[object]] = {}
        self._selection = wx.NOT_FOUND
        self._batch_depth = 0
        self._rebuilding = False
        self._index_items: Dict[int, object] = {}
        self.Bind(_CATEGORY_SELECTION_EVENT, self._on_tree_selection)
        self._rebuild()

    def bind_activation(self, handler):
        self.Bind(_CATEGORY_ACTIVATION_EVENT, handler)
        if not _USE_MAC_OUTLINE:
            # Cocoa handles disclosure clicks before sending item activation.
            self.Bind(wx.EVT_LEFT_UP, handler)

    @classmethod
    def _path_parts(cls, label: str) -> List[str]:
        base = cls._COUNT_SUFFIX.sub("", label or "").strip()
        # IPTV providers commonly encode a hierarchy with either slash or a
        # spaced greater-than sign. Keep all other punctuation literal: it can
        # be part of a broadcaster's actual category name.
        if " > " in base:
            parts = base.split(" > ")
        else:
            parts = base.split("/")
        return [part.strip() for part in parts if part.strip()] or [base]

    def Freeze(self):
        self._batch_depth += 1
        return super().Freeze()

    def Thaw(self):
        result = super().Thaw()
        self._batch_depth = max(0, self._batch_depth - 1)
        if not self._batch_depth:
            self._rebuild()
        return result

    def _changed(self):
        if not self._batch_depth:
            self._rebuild()

    def Clear(self):
        self._labels = []
        self._paths = {}
        self._selection = wx.NOT_FOUND
        self._changed()

    def Append(self, label: str, tree_path: Optional[List[object]] = None):
        self._labels.append(str(label))
        if tree_path:
            self._paths[len(self._labels) - 1] = list(tree_path)
        self._changed()
        return len(self._labels) - 1

    def Insert(self, label: str, index: int, tree_path: Optional[List[object]] = None):
        index = max(0, min(int(index), len(self._labels)))
        self._labels.insert(index, str(label))
        self._paths = {
            existing + 1 if existing >= index else existing: path
            for existing, path in self._paths.items()
        }
        if tree_path:
            self._paths[index] = list(tree_path)
        if self._selection >= index:
            self._selection += 1
        self._changed()
        return index

    def Delete(self, index: int):
        if not 0 <= index < len(self._labels):
            return
        self._labels.pop(index)
        self._paths = {
            existing - 1 if existing > index else existing: path
            for existing, path in self._paths.items()
            if existing != index
        }
        if self._selection == index:
            self._selection = wx.NOT_FOUND
        elif self._selection > index:
            self._selection -= 1
        self._changed()

    def SetString(self, index: int, label: str):
        if 0 <= index < len(self._labels):
            self._labels[index] = str(label)
            self._changed()

    def GetString(self, index: int) -> str:
        return self._labels[index] if 0 <= index < len(self._labels) else ""

    def GetCount(self) -> int:
        return len(self._labels)

    def GetSelection(self) -> int:
        return self._selection

    def SetSelection(self, index: int):
        if not 0 <= index < len(self._labels):
            self._selection = wx.NOT_FOUND
            return
        self._selection = index
        if self._batch_depth:
            return
        item = self._index_items.get(index)
        if item is not None and item.IsOk():
            self._select_item(item)
            self.EnsureVisible(item)

    def _select_item(self, item):
        if _USE_MAC_OUTLINE:
            self.Select(item)
        else:
            self.SelectItem(item)

    def _has_children(self, item):
        if _USE_MAC_OUTLINE:
            return self.GetChildCount(item) > 0
        return self.ItemHasChildren(item)

    def _selected_item(self):
        item = super().GetSelection()
        return item if item is not None and item.IsOk() else None

    def ToggleSelectedBranch(self):
        item = self._selected_item()
        if item is not None and self._has_children(item):
            if self.IsExpanded(item):
                self.Collapse(item)
            else:
                self.Expand(item)

    def navigate_right(self):
        item = self._selected_item()
        if item is None or not self._has_children(item):
            return
        if not _USE_MAC_OUTLINE or not self.IsExpanded(item):
            self.Expand(item)
            return
        # A second Right on an open branch moves into it without activating it.
        child = self.GetNthChild(item, 0)
        self._select_item(child)
        self.EnsureVisible(child)

    def navigate_left(self):
        item = self._selected_item()
        if item is None:
            return
        if self._has_children(item) and (not _USE_MAC_OUTLINE or self.IsExpanded(item)):
            self.Collapse(item)
            return
        if _USE_MAC_OUTLINE:
            # Move out of a leaf or closed branch so its parent can be closed.
            parent = self.GetItemParent(item)
            if parent.IsOk():
                self._select_item(parent)
                self.EnsureVisible(parent)

    @classmethod
    def _leaf_text(cls, label: str, leaf: object) -> str:
        """Display just the last path segment, retaining its channel count."""
        suffix_match = cls._COUNT_SUFFIX.search(label or "")
        suffix = suffix_match.group(0) if suffix_match else ""
        if isinstance(leaf, tuple):
            leaf = leaf[-1]
        return str(leaf) + suffix

    def _on_tree_selection(self, event):
        if self._rebuilding:
            event.Skip()
            return
        item = event.GetItem()
        # wxMSW returns a fresh ``sip.voidptr`` wrapper from GetID() on each
        # call, so it is not a stable dictionary key. TreeItemId comparison is.
        self._selection = next(
            (index for index, known_item in self._index_items.items() if item == known_item),
            wx.NOT_FOUND,
        )
        event.Skip()

    def _rebuild(self):
        # Rebuild only when a batched category refresh is complete.
        self._rebuilding = True
        try:
            self.DeleteAllItems()
            self._index_items = {}
            root = dv.DataViewItem() if _USE_MAC_OUTLINE else self.AddRoot(_("Categories"))
            paths = [self._paths.get(index) or self._path_parts(label)
                     for index, label in enumerate(self._labels)]
            # DataViewTreeCtrl has an implicit root and needs to know which
            # rows are containers before appending any children.
            branches = set()
            if _USE_MAC_OUTLINE:
                branches = {tuple(parts[:depth]) for parts in paths for depth in range(1, len(parts))}
            path_items: Dict[Tuple[object, ...], object] = {}
            for index, (label, parts) in enumerate(zip(self._labels, paths)):
                parent = root
                path: List[object] = []
                for part_index, part in enumerate(parts):
                    path.append(part)
                    path_key = tuple(path)
                    item = path_items.get(path_key)
                    if item is None:
                        text = self._leaf_text(label, part) if part_index == len(parts) - 1 else (
                            str(part[-1]) if isinstance(part, tuple) else str(part)
                        )
                        append = self.AppendContainer if path_key in branches else self.AppendItem
                        item = append(parent, text)
                        path_items[path_key] = item
                    elif part_index == len(parts) - 1:
                        # The category itself may also be a branch. Its own label
                        # includes its channel count, while its children stay put.
                        self.SetItemText(item, self._leaf_text(label, part))
                    parent = item
                self._index_items[index] = parent
            # A source's categories are visible immediately under its branch.
            # The user can still collapse any branch with Left; this only sets
            # the useful initial state after a playlist/category refresh.
            for item in path_items.values():
                if item.IsOk() and self._has_children(item):
                    self.Expand(item)
        finally:
            self._rebuilding = False
        if 0 <= self._selection < len(self._labels):
            item = self._index_items.get(self._selection)
            if item is not None and item.IsOk():
                self._select_item(item)


class _VirtualChannelList(wx.ListCtrl):
    """Virtual, single-column list for the main channel / search-results list.

    Backed by the frame's ``displayed`` model (a list of {"type","data"[, "label"]}
    entries); only visible rows are realized, so 50k-300k entries stay responsive for the
    UI and NVDA. Exposes a small wx.ListBox-compatible API (GetSelection / SetSelection /
    GetCount / Clear) so the existing selection code did not need to change when the control
    was switched from wx.ListBox to a virtual wx.ListCtrl. This same virtual-ListCtrl pattern
    is already used (and screen-reader tested) by _VirtualWhatsOnList below.
    """

    def __init__(self, parent, frame):
        super().__init__(
            parent,
            style=wx.LC_REPORT | wx.LC_NO_HEADER | wx.LC_SINGLE_SEL | wx.LC_VIRTUAL,
            name="Channels",
        )
        # The constructor's name= never reaches NVDA on SysListView32; the
        # explicit accessible name does, so the list is announced as a name
        # instead of a bare "list". Same rule as _AccessibleCategoryTree.
        self.SetName(_("Channels"))
        if hasattr(self, "SetAccessibleName"):
            self.SetAccessibleName(_("Channels"))
        self._frame = frame
        self.InsertColumn(0, "")
        self.SetItemCount(0)
        self.Bind(wx.EVT_SIZE, self._on_size)

    def _on_size(self, event):
        # Keep the single column as wide as the control so long names aren't clipped.
        width = self.GetClientSize().width
        if width > 0:
            self.SetColumnWidth(0, width)
        event.Skip()

    def OnGetItemText(self, item, column):
        disp = self._frame.displayed
        if 0 <= item < len(disp):
            entry = disp[item]
            label = entry.get("label")
            if label is not None:
                return label
            data = entry.get("data") or {}
            name = data.get("name", "")
            # getattr rather than a direct call: the non-GUI test doubles that stand
            # in for the frame only supply displayed.
            decorate = getattr(self._frame, "_decorate_channel_label", None)
            return decorate(name, data) if callable(decorate) else name
        return ""

    def announce_item(self, index: int):
        """Re-fire focus for one row so a screen reader reads its new text.

        Only the focus state is cycled. Cycling the selection too would re-run the
        EPG lookup for the row and re-enter ``on_highlight`` for no benefit.
        """
        if index is None or not (0 <= index < self.GetItemCount()):
            return
        try:
            selected = self.GetFirstSelected() == index
            self.RefreshItem(index)
            self.SetItemState(index, 0, wx.LIST_STATE_FOCUSED)
            self.SetItemState(index, wx.LIST_STATE_FOCUSED, wx.LIST_STATE_FOCUSED)
            # GTK can clear selection as a side effect of cycling focus.
            if selected and self.GetFirstSelected() == wx.NOT_FOUND:
                self.Select(index)
        except Exception:
            LOG.debug("_VirtualChannelList.announce_item: ignored exception", exc_info=True)

    def _clear_active_item_state(self, minimum_index: int = 0):
        """Clear selected/focused state for active rows at or after an index."""
        old = self.GetItemCount()
        for idx in {self.GetFirstSelected(), self.GetFocusedItem()}:
            if idx is not None and minimum_index <= idx < old:
                try:
                    self.SetItemState(
                        idx,
                        0,
                        wx.LIST_STATE_SELECTED | wx.LIST_STATE_FOCUSED,
                    )
                except Exception:
                    LOG.debug("_VirtualChannelList._clear_active_item_state: ignored exception", exc_info=True)

    def _set_count_safe(self, count: int, *, active_state_cleared: bool = False):
        """Resync the native item count, dropping stale selection/focus first.

        Shrinking a virtual SysListView32 while its focused/selected item index
        is >= the new count leaves MSAA/UIA holding a stale index, which can
        crash NVDA. Clear those item states before the shrink.
        """
        old = self.GetItemCount()
        if count < old:
            if not active_state_cleared:
                self._clear_active_item_state(count)
            LOG.debug("channel list count %d -> %d", old, count)
        self.SetItemCount(count)

    def replace_contents(self, entries: List[Dict[str, str]]):
        """Replace the backing rows while keeping native indexes valid.

        ``SetItemCount`` can trigger synchronous MSAA/UIA item queries. On a
        shrink, reduce the native count while the old model still serves all
        remaining indexes, then swap to the new model. On a grow, install the
        new model first so every existing index remains valid. Clear active
        state for *every* replacement, even when the old index would fit the
        new count: it represents a different logical row after a search.
        """
        if not isinstance(entries, list):
            entries = list(entries)
        old_count = self.GetItemCount()
        new_count = len(entries)
        self._clear_active_item_state()

        if new_count < old_count:
            self._set_count_safe(new_count, active_state_cleared=True)
            self._frame.displayed = entries
        else:
            self._frame.displayed = entries
            self._set_count_safe(new_count, active_state_cleared=True)

        self.Refresh()

    def set_virtual_count(self):
        """Resync the control to the current length of frame.displayed."""
        self._set_count_safe(len(self._frame.displayed))
        width = self.GetClientSize().width
        if width > 0:
            self.SetColumnWidth(0, width)

    # --- wx.ListBox-compatible shims so existing call sites keep working ---
    def GetSelection(self):
        return self.GetFirstSelected()

    def SetSelection(self, index):
        if index is None or index < 0:
            return
        if index < self.GetItemCount():
            self.Select(index)
            self.Focus(index)
            self.EnsureVisible(index)

    def GetCount(self):
        return self.GetItemCount()

    def Clear(self):
        self._set_count_safe(0)


class _VirtualWhatsOnList(wx.ListCtrl):
    """Virtual list control for fast loading of What's on Now."""

    def __init__(self, parent, dialog):
        super().__init__(parent, style=wx.LC_REPORT | wx.LC_SINGLE_SEL | wx.LC_VIRTUAL)
        self.dialog = dialog

    def OnGetItemText(self, item, column):
        if 0 <= item < len(self.dialog.filtered_programs):
            prog = self.dialog.filtered_programs[item]
            title = prog.get("title") or _("(No title)")
            channel = prog.get("channel_label") or prog.get("channel_name") or _("Unknown")
            if prog.get("time_label"):
                return f"{channel} – {title} – {prog['time_label']}"
            return f"{title} - {channel}"
        return ""
