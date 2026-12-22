"""Validated keyboard shortcuts shared by the main window and player."""

import logging

import wx
from i18n import gettext as _, N_

LOG = logging.getLogger(__name__)


def searchable_commands(config, query="", translate=_):
    """All configurable commands, searched against current translated labels/keys."""
    needle = str(query).strip().casefold()
    rows = []
    for context, names in LABELS.items():
        bindings = effective(config, context)
        for action, label in names.items():
            name = translate(label)
            display = name + ": " + bindings[action]
            if context == "player":
                display = translate("Built-in Player") + " — " + display
            if not needle or needle in display.casefold():
                rows.append((context, action, name, display))
    return rows

MAIN = {
    "playlist_manager": ("Ctrl+M", 4001),
    "epg_manager": ("Ctrl+E", 4002),
    "import_epg": ("Ctrl+I", 4003),
    "exit": ("Ctrl+Q", 4004),
    "play_pause": ("Ctrl+Shift+P", 4010),
    "stop": ("Ctrl+Shift+S", 4011),
    "cast": ("Ctrl+Shift+C", 4012),
    "volume_up": ("Ctrl+Up", 4015),
    "volume_down": ("Ctrl+Down", 4016),
    "record": ("Ctrl+Shift+R", 4017),
    "account": ("Ctrl+Shift+A", 4018),
    "favorite": ("Ctrl+D", 4019),
    "downloads": ("Ctrl+Shift+D", 4020),
    "show_player": ("Ctrl+Shift+J", 4021),
    "previous_channel": ("Ctrl+0", 4022),
    "channel_number": ("Ctrl+G", 4023),
    "recent_channels": ("Ctrl+H", 4024),
    "whats_on_now": ("Ctrl+W", 4025),
    "what_is_playing": ("Ctrl+Shift+I", 4026),
    "mute": ("Ctrl+Shift+M", 4027),
    "next_in_list": ("Ctrl+PageDown", 4028),
    "previous_in_list": ("Ctrl+PageUp", 4029),
}

PLAYER = {
    "previous_episode": "Ctrl+PageUp",
    "next_episode": "Ctrl+PageDown",
    "subtitle_timing": "Ctrl+Shift+T",
    "mute": "M",
    "seek_back_10": "Ctrl+Left",
    "seek_forward_10": "Ctrl+Right",
    "seek_back_60": "Ctrl+Shift+Left",
    "seek_forward_60": "Ctrl+Shift+Right",
    "go_to_time": "Ctrl+T",
    "media_time": "T",
    "play_pause": "Ctrl+P",
    "stop": "Ctrl+S",
    "record": "Ctrl+R",
    "cast": "Ctrl+C",
    "volume_up": "Up",
    "volume_down": "Down",
    "audio_track": "A",
    "subtitles": "S",
    "speak_subtitles": "Shift+S",
    "read_subtitle": "C",
    "previous_subtitle": "PageUp",
    "next_subtitle": "PageDown",
    "fullscreen": "F11",
    "hide": "Ctrl+W",
    "exit": "Ctrl+Q",
    "what_is_playing": "I",
    "next_in_list": "N",
    "previous_in_list": "P",
    "stream_details": "Shift+I",
}

# Menu labels, so a conflict names the command the user knows, not the internal key.
LABELS = {
    "main": {
        "mute": N_("Mute / Unmute"),
        "playlist_manager": N_("Playlist Manager"),
        "epg_manager": N_("EPG Manager"),
        "import_epg": N_("Import EPG to DB"),
        "exit": N_("Exit"),
        "play_pause": N_("Play/Pause"),
        "stop": N_("Stop"),
        "cast": N_("Cast / Connect..."),
        "volume_up": N_("Volume Up"),
        "volume_down": N_("Volume Down"),
        "record": N_("Start Recording"),
        "account": N_("Account Info"),
        "favorite": N_("Add to Favorites"),
        "downloads": N_("Show Downloads"),
        "show_player": N_("Show Built-in Player"),
        "previous_channel": N_("Previous Channel"),
        "channel_number": N_("Go to Channel Number..."),
        "recent_channels": N_("Recently Watched..."),
        "whats_on_now": N_("What's on Now"),
        "what_is_playing": N_("What Is Playing"),
        "next_in_list": N_("Next Channel in List"),
        "previous_in_list": N_("Previous Channel in List"),
    },
    "player": {
        "previous_episode": N_("Previous Episode"),
        "next_episode": N_("Next Episode"),
        "subtitle_timing": N_("Subtitle Timing..."),
        "mute": N_("Mute / Unmute"),
        "seek_back_10": N_("Back 10 Seconds"),
        "seek_forward_10": N_("Forward 10 Seconds"),
        "seek_back_60": N_("Back 60 Seconds"),
        "seek_forward_60": N_("Forward 60 Seconds"),
        "go_to_time": N_("Go to Time..."),
        "media_time": N_("Playback Time"),
        "play_pause": N_("Play/Pause"),
        "stop": N_("Stop"),
        "record": N_("Record"),
        "cast": N_("Cast..."),
        "volume_up": N_("Volume Up"),
        "volume_down": N_("Volume Down"),
        "audio_track": N_("Audio Track"),
        "subtitles": N_("Subtitles"),
        "speak_subtitles": N_("Speak Subtitles"),
        "read_subtitle": N_("Read Current Subtitle"),
        "previous_subtitle": N_("Previous Subtitle"),
        "next_subtitle": N_("Next Subtitle"),
        "fullscreen": N_("Toggle Full Screen"),
        "hide": N_("Hide Window"),
        "exit": N_("Exit Player"),
        "what_is_playing": N_("What Is Playing"),
        "next_in_list": N_("Next Channel in List"),
        "previous_in_list": N_("Previous Channel in List"),
        "stream_details": N_("Stream Information..."),
    },
}


def parse(value: str):
    entry = wx.AcceleratorEntry()
    if not isinstance(value, str) or not entry.FromString(value.strip()):
        raise ValueError(_("Invalid keyboard shortcut."))
    return entry.GetFlags(), entry.GetKeyCode(), entry.ToString()


def _allowed(context: str, flags: int, key: int) -> bool:
    """True when the app can live with this shortcut.

    A main-window shortcut without Ctrl or Alt would swallow ordinary typing
    in the search box, and F1 is the help key.
    """
    if key == wx.WXK_F1:
        return False
    if context == "main" and not flags & (wx.ACCEL_CTRL | wx.ACCEL_ALT):
        return False
    return True


def effective(config: dict, context: str) -> dict:
    """The shortcuts in force: the defaults with the valid overrides applied.

    An override is checked here as well as where the app writes one: the
    config file is the user's, and a hand-edited entry must not install a
    shortcut that swallows ordinary typing.
    """
    defaults = MAIN if context == "main" else PLAYER
    saved = config.get("shortcuts") if isinstance(config, dict) else {}
    saved = saved if isinstance(saved, dict) else {}
    result = {}
    for action, spec in defaults.items():
        default = spec[0] if context == "main" else spec
        override = saved.get(context + "." + action)
        value = default
        if override:
            try:
                flags, key, label = parse(override)
            except ValueError:
                LOG.debug("Ignoring an invalid shortcut override: %r", override, exc_info=True)
            else:
                if _allowed(context, flags, key):
                    value = label
        result[action] = value
    # Adding a new default must not steal an existing personal shortcut. Keep
    # an explicit mute binding as chosen; otherwise pick a free modified key.
    additions = ('mute', 'previous_episode', 'next_episode', 'subtitle_timing') if context == 'player' else ('mute',)
    for addition in additions:
        if context + '.' + addition in saved:
            continue
        used = {parse(value)[:2] for action, value in result.items() if action != addition}
        if parse(result[addition])[:2] in used:
            for letter in "MABCDEFGHIJKLMNOPQRSTUVWXYZ":
                alternative = "Ctrl+Alt+Shift+" + letter
                if parse(alternative)[:2] not in used:
                    result[addition] = alternative
                    break
    return result


def set_shortcut(config: dict, context: str, action: str, value: str) -> None:
    defaults = MAIN if context == "main" else PLAYER
    if action not in defaults:
        raise ValueError(_("Unknown command."))
    default = defaults[action][0] if context == "main" else defaults[action]
    value = parse(value)[2] if value.strip() else default
    flags, key, _label = parse(value)
    if not _allowed(context, flags, key):
        if key == wx.WXK_F1:
            raise ValueError(_("F1 is reserved for Help."))
        raise ValueError(_("Main-window shortcuts need Ctrl or Alt."))
    current = effective(config, context)
    for other, existing in current.items():
        if other != action and parse(existing)[:2] == (flags, key):
            raise ValueError(_("Shortcut conflicts with {command}.").format(
                command=_(LABELS["main" if context == "main" else "player"][other])))
    saved = config.get("shortcuts")
    saved = dict(saved) if isinstance(saved, dict) else {}
    key_name = context + "." + action
    if value == default:
        saved.pop(key_name, None)
    else:
        saved[key_name] = value
    config["shortcuts"] = saved


def main_entries(config: dict):
    keys = effective(config, "main")
    return [(*parse(keys[action])[:2], command_id)
            for action, (_default, command_id) in MAIN.items()]
