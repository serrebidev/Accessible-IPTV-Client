"""Channel up/down, sort order, hidden categories, film details and playback settings."""
import wx

import favorites
import options
import user_guide
import viewing_tools
from accessible_tools_ui import ChoiceDialog, error_box, standard_buttons
from background_tasks import start_operation
from i18n import gettext as _
from modal_guard import message_box, show_modal
from personal_tools_ui import show_text


class CategoriesDialog(wx.Dialog):
    """Every category with a check box; the unchecked ones are hidden."""

    def __init__(self, parent, labels, checked):
        super().__init__(parent, title=_("Choose Categories..."), size=(560, 560),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        layout = wx.BoxSizer(wx.VERTICAL)
        label = _("Categories to show (Space checks or unchecks):")
        layout.Add(wx.StaticText(self, label=label), 0, wx.LEFT | wx.TOP, 8)
        self.list = wx.CheckListBox(self, choices=labels)
        self.list.SetName(label)
        self.list.SetCheckedItems(checked)
        if labels:
            self.list.SetSelection(0)
        layout.Add(self.list, 1, wx.EXPAND | wx.ALL, 8)
        row = wx.BoxSizer(wx.HORIZONTAL)
        for text, items in ((_("Show All"), range(len(labels))), (_("Hide All"), ())):
            button = wx.Button(self, label=text)
            button.Bind(wx.EVT_BUTTON, lambda event, rows=items: self.list.SetCheckedItems(rows))
            row.Add(button, 0, wx.ALL, 4)
        layout.Add(row, 0, wx.ALL, 4)
        layout.Add(standard_buttons(self), 0, wx.EXPAND | wx.ALL, 8)
        self.SetSizer(layout)
        user_guide.set_help_topic(self, "categories")
        self.list.SetFocus()


class GuideShiftDialog(wx.Dialog):
    """One number of minutes for each guide the app imports."""

    def __init__(self, parent, labels, shifts):
        super().__init__(parent, title=_("Guide Time Shift..."), size=(620, 420),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        self.shifts = list(shifts)
        self.row = 0
        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(wx.StaticText(self, label=_("Programme guides")), 0, wx.LEFT | wx.TOP, 8)
        self.list = wx.ListBox(self, choices=labels)
        self.list.SetName(_("Programme guides"))
        self.list.SetSelection(0)
        layout.Add(self.list, 1, wx.EXPAND | wx.ALL, 8)
        limit = viewing_tools.MAX_GUIDE_SHIFT_MINUTES
        label = _("Move this guide's times by this many minutes (negative is earlier, 0 is no change):")
        layout.Add(wx.StaticText(self, label=label), 0, wx.LEFT | wx.TOP, 8)
        self.minutes = wx.SpinCtrl(self, min=-limit, max=limit, initial=self.shifts[0])
        self.minutes.SetName(label)
        self.minutes.SetIncrement(30)
        layout.Add(self.minutes, 0, wx.EXPAND | wx.ALL, 8)
        layout.Add(standard_buttons(self), 0, wx.EXPAND | wx.ALL, 8)
        self.SetSizer(layout)
        self.list.Bind(wx.EVT_LISTBOX, self._select)
        user_guide.set_help_topic(self, "epg-manager")
        self.list.SetFocus()

    def _select(self, _event):
        self.shifts[self.row] = self.minutes.GetValue()
        self.row = max(0, self.list.GetSelection())
        self.minutes.SetValue(self.shifts[self.row])

    def values(self):
        self.shifts[self.row] = self.minutes.GetValue()
        return self.shifts


class PlaybackSettingsDialog(wx.Dialog):
    """Settings that could only be changed by editing the settings file."""

    def __init__(self, parent, config):
        super().__init__(parent, title=_("Playback and Refresh Settings..."))
        layout = wx.BoxSizer(wx.VERTICAL)
        self.fields = {}
        for key, label, low, high, default in (
                ("internal_player_buffer_seconds", _("Built-in player buffer (seconds):"), 1, 300, 1),
                ("internal_player_max_buffer_seconds",
                 _("Largest buffer after connection trouble (seconds):"), 1, 300, 30),
                ("internal_player_variant_max_mbps",
                 _("Highest stream quality to choose (Mbps, 0 is no limit):"), 0, 500, 0),
                ("playlist_refresh_hours",
                 _("Refresh playlists every (hours, 0 is only at start):"), 0, viewing_tools.MAX_REFRESH_HOURS,
                 viewing_tools.DEFAULT_REFRESH_HOURS),
                ("epg_auto_import_interval_hours",
                 _("Import the programme guide every (hours, 0 is at every start):"), 0, 720, 6)):
            try:
                value = round(float(config.get(key, default)))
            except (TypeError, ValueError, OverflowError):
                value = default
            value = max(low, min(high, value))
            layout.Add(wx.StaticText(self, label=label), 0, wx.LEFT | wx.TOP, 8)
            control = wx.SpinCtrl(self, min=low, max=high, initial=value)
            control.SetName(label)
            layout.Add(control, 0, wx.EXPAND | wx.ALL, 8)
            self.fields[key] = (control, value)
        self.start = wx.CheckBox(self, label=_("Play the last watched channel when the app starts"))
        self.start.SetValue(config.get("play_last_channel_at_start") is True)
        layout.Add(self.start, 0, wx.ALL, 8)
        layout.Add(standard_buttons(self), 0, wx.EXPAND | wx.ALL, 8)
        self.SetSizerAndFit(layout)
        self.Bind(wx.EVT_BUTTON, self.accept, id=wx.ID_OK)
        user_guide.set_help_topic(self, "options")

    def accept(self, _event):
        if (self.fields["internal_player_buffer_seconds"][0].GetValue()
                > self.fields["internal_player_max_buffer_seconds"][0].GetValue()):
            error_box(self, _("The largest buffer must be at least as long as the normal buffer."))
            return
        self.EndModal(wx.ID_OK)

    def changes(self):
        """Only what the user changed: a saved fraction such as 0.5 must survive."""
        result = {key: control.GetValue() for key, (control, before) in self.fields.items()
                  if control.GetValue() != before}
        if result.get("internal_player_max_buffer_seconds") == 18:
            # A saved 18 is read as the old default and replaced by the new one.
            result["internal_player_max_buffer_seconds"] = 18.1
        result["play_last_channel_at_start"] = self.start.GetValue()
        return result


class ViewingToolsMixin:
    # -- menus ---------------------------------------------------------- #
    def _add_viewing_tools_menu(self, menu):
        for label, handler, topic in (
                (self._shortcut_label(_("Next Channel in List"), "next_in_list"),
                 lambda event: self._step_channel(1), "channel-list"),
                (self._shortcut_label(_("Previous Channel in List"), "previous_in_list"),
                 lambda event: self._step_channel(-1), "channel-list"),
                (_("Sort Channels..."), self._choose_channel_sort, "channel-list"),
                (_("Choose Categories..."), self._choose_categories, "categories")):
            item = menu.Append(wx.ID_ANY, label)
            menu.Bind(wx.EVT_MENU, handler, item)
            user_guide.set_menu_help(self, item, topic)

    def _add_viewing_settings_menu(self, menu):
        for label, handler, topic in (
                (_("Playback and Refresh Settings..."), self._configure_playback, "options"),
                (_("Guide Time Shift..."), self._configure_guide_shift, "epg-manager")):
            item = menu.Append(wx.ID_ANY, label)
            menu.Bind(wx.EVT_MENU, handler, item)
            user_guide.set_menu_help(self, item, topic)

    # -- order ---------------------------------------------------------- #
    def _in_chosen_order(self, channels):
        config = getattr(self, "config", None) or {}
        return viewing_tools.sort_channels(channels, config.get("channel_sort"))

    def _choose_channel_sort(self, _event=None):
        labels = [_("Playlist order"), _("Name"), _("Channel number"),
                  _("Newest first (movies and series)")]
        current = self.config.get("channel_sort")
        with ChoiceDialog(self, _("Sort channels by:"), _("Sort Channels..."), labels) as dialog:
            user_guide.set_help_topic(dialog, "channel-list")
            dialog.SetSelection(viewing_tools.SORT_MODES.index(current)
                                if current in viewing_tools.SORT_MODES else 0)
            if show_modal(dialog) != wx.ID_OK:
                return
            mode = viewing_tools.SORT_MODES[dialog.GetSelection()]
        try:
            self._save_tool_settings({"channel_sort": mode})
        except OSError as error:
            error_box(self, error)
            return
        self._refresh_current_view()

    def _refresh_current_view(self):
        if self.view_mode != "vod":
            self._refresh_group_ui(preserve_focus=True)
        elif self.vod_loaded:
            self._refresh_vod_group_ui()

    # -- channel up/down ------------------------------------------------ #
    def _step_channel(self, step):
        """Play the next or previous live channel of the list on screen."""
        playing = getattr(self, "_internal_player_channel", None)
        if playing and getattr(self, "_internal_player_stream_kind", "live") != "live":
            self._show_playing_info(_("Next and previous channel work during live playback."))
            return
        if not playing:
            recent = self._recent_channels()
            playing = recent[0] if recent else None
        rows = []
        if self.view_mode == "live":
            rows = [row["data"] for row in self.displayed if row.get("type") == "channel"]
        channel = viewing_tools.adjacent_channel(rows, playing, step)
        if channel is None:
            # The playing channel is not on screen: walk its own category.
            own = [ch for ch in self._source_for_group(("category", str((playing or {}).get("group") or _("Uncategorized"))))
                   if ch.get("playlist-id") == (playing or {}).get("playlist-id")]
            channel = viewing_tools.adjacent_channel(self._in_chosen_order(own), playing, step)
        if channel is None:
            channel = self._selected_channel() if self.view_mode == "live" else None
        if channel is None:
            self._show_playing_info(_("Select a channel first."))
            return
        index = next((i for i, row in enumerate(self.displayed) if row.get("data") is channel), None)
        if index is not None:
            self.channel_list.SetSelection(index)
        self._play_live_channel(channel)

    def _play_last_channel_at_start(self):
        """Once, after the first playlist load, and only if nothing was started meanwhile."""
        if getattr(self, "_start_channel_considered", False):
            return
        self._start_channel_considered = True
        if (self.config.get("play_last_channel_at_start") is not True
                or getattr(self, "_playback_request", None) is not None
                or getattr(self, "_continuation_request", 0)):
            return
        recent = self._recent_channels()
        if recent:
            wx.CallAfter(self._play_live_channel, recent[0])

    # -- hidden categories ---------------------------------------------- #
    def _hidden_categories(self):
        config = getattr(self, "config", None) or {}
        return viewing_tools.normalize_hidden(config.get("hidden_categories"))

    def _save_hidden_categories(self, hidden):
        try:
            self._save_tool_settings({"hidden_categories": sorted(map(list, hidden))})
        except OSError as error:
            error_box(self, error)
            return False
        self._refresh_current_view()
        return True

    def _choose_categories(self, _event=None):
        if self.view_mode == "vod":
            rows = [((viewing_tools.VOD_SCOPE, label), label, len(self.vod_groups.get(label, ())))
                    for label in self.vod_group_order]
        else:
            counts = {}
            for channel in self.scoped_all_channels(include_hidden=True):
                key = viewing_tools.category_of(channel)
                counts[key] = counts.get(key, 0) + 1
            from main import _source_scope_id

            names = {_source_scope_id(source): self._scope_choice_label(source)
                     for source in self._scoped_sources()}
            several = len({scope for scope, _name in counts}) > 1
            rows = sorted(((key, f"{key[1]} — {names.get(key[0]) or _('Other playlists')}" if several else key[1], count)
                           for key, count in counts.items()), key=lambda row: row[1].casefold())
        if not rows:
            self._show_playing_info(_("There are no categories to choose from yet."))
            return
        hidden = self._hidden_categories()
        dialog = CategoriesDialog(self, [f"{label} ({count})" for _key, label, count in rows],
                                  [i for i, row in enumerate(rows) if row[0] not in hidden])
        try:
            if show_modal(dialog) != wx.ID_OK:
                return
            shown = set(dialog.list.GetCheckedItems())
        finally:
            dialog.Destroy()
        listed = {row[0] for row in rows}
        self._save_hidden_categories(
            (hidden - listed) | {row[0] for i, row in enumerate(rows) if i not in shown})

    def _selected_category(self):
        """The hideable categories behind the selected row, and its name."""
        index = self.group_list.GetSelection()
        keys = getattr(self, "_vod_keys", []) if self.view_mode == "vod" else self._group_keys
        if not 0 <= index < len(keys):
            return set(), ""
        key = keys[index]
        if self.view_mode == "vod":
            if key in (viewing_tools.ALL_VOD, favorites.FAVORITES_GROUP):
                return set(), ""
            return {(viewing_tools.VOD_SCOPE, key)}, key
        if key in ("All Channels", favorites.FAVORITES_GROUP) or key[0] == "playlist-all":
            return set(), ""
        name = key[-1] if isinstance(key, tuple) else key
        return {viewing_tools.category_of(channel) for channel in self._source_for_group(key)}, name

    def _on_category_context_menu(self, _event):
        pairs, name = self._selected_category()
        menu = wx.Menu()

        def hide_category(_evt):
            if self._save_hidden_categories(self._hidden_categories() | pairs):
                self._show_playing_info(_("{name} is hidden. Choose Categories shows it again.").format(name=name))

        if pairs:
            menu.Bind(wx.EVT_MENU, hide_category, menu.Append(
                wx.ID_ANY, _("Hide {name}").format(name=name.replace("&", "&&"))))
        for label, handler in ((_("Choose Categories..."), self._choose_categories),
                               (_("Sort Channels..."), self._choose_channel_sort)):
            item = menu.Append(wx.ID_ANY, label)
            menu.Bind(wx.EVT_MENU, handler, item)
        try:
            self.group_list.PopupMenu(menu)
        finally:
            menu.Destroy()

    # -- films and series ------------------------------------------------ #
    def _favorite_target(self):
        """What Ctrl+D acts on: a channel, a film or a whole series."""
        index = self.channel_list.GetSelection()
        if 0 <= index < len(self.displayed) and self.displayed[index].get("type") == "vod_series":
            return self.displayed[index]["data"]
        return self._selected_channel()

    def _vod_favorite_changed(self):
        index = self.channel_list.GetSelection()
        if self.vod_current_group == favorites.FAVORITES_GROUP and not self._vod_series_return_group:
            items = self._vod_items(favorites.FAVORITES_GROUP)
            if not items:
                self._refresh_vod_group_ui()
                return
            self._vod_show_items(items)
            self.channel_list.SetSelection(min(max(index, 0), len(items) - 1))
        elif 0 <= index < len(self.displayed) and "plain" in self.displayed[index]:
            row = self.displayed[index]
            row["label"] = self._decorate_channel_label(row["plain"], row["data"])
        self._announce_channel_row()

    def _show_series_context_menu(self, series):
        menu = wx.Menu()
        menu.Bind(wx.EVT_MENU, lambda event: self._vod_open_series(series), menu.Append(wx.ID_ANY, _("Show Episodes")))
        menu.Bind(wx.EVT_MENU, lambda event: self._toggle_favorite(series),
                  menu.Append(wx.ID_ANY, self._favorite_action_label(series)))
        self._add_vod_details_item(menu, series)
        try:
            self.channel_list.PopupMenu(menu)
        finally:
            menu.Destroy()

    def _add_vod_details_item(self, menu, item):
        client = self.provider_clients.get(item.get("provider-id"))
        if item.get("resume-type") == "movie" and item.get("resume-id") is not None:
            method, identity = "get_vod_info", item["resume-id"]
        elif item.get("series_id") is not None:
            method, identity = "get_series_info", item["series_id"]
        else:
            return
        if not callable(getattr(client, method, None)):
            return
        entry = menu.Append(wx.ID_ANY, _("Details") + "...")
        menu.Bind(wx.EVT_MENU, lambda event: self._show_vod_details(item, getattr(client, method), identity), entry)

    def _show_vod_details(self, item, fetch, identity):
        def ready(payload, error):
            if getattr(self, "_closing_application", False):
                return
            if error is not None:
                message_box(_("Could not load the details:\n{error}").format(error=error),
                            _("Details"), wx.OK | wx.ICON_WARNING, parent=self)
                return
            show_text(self, _("Details"), viewing_tools.media_details(
                favorites.display_name(item), payload), "video-on-demand")

        self._show_playing_info(_("Loading details…"))
        start_operation(self, "vod-details", lambda: fetch(identity), ready, wx.CallAfter)

    # -- settings --------------------------------------------------------- #
    def _configure_playback(self, _event=None):
        dialog = PlaybackSettingsDialog(self, self.config)
        try:
            if show_modal(dialog) != wx.ID_OK:
                return
            self._save_tool_settings(dialog.changes())
        except OSError as error:
            error_box(self, error)
            return
        finally:
            dialog.Destroy()
        settings = options.resolve_internal_player_settings(self.config)
        frame = getattr(self, "_internal_player_frame", None)
        if frame and not getattr(frame, "_destroyed", False):
            frame.apply_buffer_settings(settings)
        self.start_refresh_timer()

    def _configure_guide_shift(self, _event=None):
        from playlist import source_name_key

        sources = [src for src in self.epg_sources if isinstance(src, str)]
        if not sources:
            message_box(_("No EPG sources configured. Please add one in File > EPG Manager."),
                        _("No Sources"), wx.OK | wx.ICON_WARNING, parent=self)
            return
        saved = self.config.get("epg_time_shifts")
        saved = dict(saved) if isinstance(saved, dict) else {}
        names = self.config.get("epg_names")
        names = names if isinstance(names, dict) else {}
        keys = [source_name_key(src) for src in sources]
        # The part after "?" can hold an account's password.
        labels = [names.get(key) or src.split("?", 1)[0] for key, src in zip(keys, sources)]
        before = [viewing_tools.guide_shift(saved, key) for key in keys]
        dialog = GuideShiftDialog(self, labels, before)
        try:
            if show_modal(dialog) != wx.ID_OK or dialog.values() == before:
                return
            if self.epg_importing:
                # The running import read the old times and would be recorded as the new ones.
                message_box(_("EPG import is already in progress."), _("In Progress"),
                            wx.OK | wx.ICON_INFORMATION, parent=self)
                return
            for key, minutes in zip(keys, dialog.values()):
                saved.pop(key, None)
                if minutes:
                    saved[key] = minutes
            self._save_tool_settings({"epg_time_shifts": saved})
        except OSError as error:
            error_box(self, error)
            return
        finally:
            dialog.Destroy()
        self.start_epg_import_background(force=True, notify=True)
