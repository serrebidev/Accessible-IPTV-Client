"""Channel order, hidden categories, channel up/down and media details.

wx-free, so the rules can be tested headlessly. viewing_tools_ui.py owns the
dialogs and menu items.
"""
import datetime
import html
import math

import favorites
from i18n import gettext as _
from playlist_index import channel_number

SORT_PLAYLIST, SORT_NAME, SORT_NUMBER, SORT_NEWEST = "playlist", "name", "number", "newest"
SORT_MODES = (SORT_PLAYLIST, SORT_NAME, SORT_NUMBER, SORT_NEWEST)
# The playlist slot of a hidden film or series category, which has no playlist.
VOD_SCOPE = "vod"
# Category key for the whole film and series catalogue.
ALL_VOD = "All Movies and Series"
DEFAULT_REFRESH_HOURS = 3
MAX_REFRESH_HOURS = 168
MAX_GUIDE_SHIFT_MINUTES = 24 * 60


def number_of(channel):
    """The channel number a playlist or portal gives, as canonical digits or ""."""
    data = channel.get("provider-data") or {}
    portal = data.get("number") if isinstance(data, dict) and channel.get("provider-type") == "stalker" else ""
    return channel_number(channel.get("number") or channel.get("tvg-chno") or portal)


def _added(channel):
    try:
        value = float(channel.get("added") or 0)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    return value if math.isfinite(value) else 0.0


def sort_channels(channels, mode):
    """``channels`` in the chosen order; ties and unknown values keep playlist order."""
    if mode == SORT_NAME:
        return sorted(channels, key=lambda ch: favorites.display_name(ch).casefold())
    if mode == SORT_NUMBER:
        def key(channel):
            digits = number_of(channel)
            # Digits of equal length compare like numbers, whatever their size.
            return (not digits, len(digits), digits)
        return sorted(channels, key=key)
    if mode == SORT_NEWEST:
        return sorted(channels, key=_added, reverse=True)
    return channels


def normalize_hidden(value):
    """The saved ``[playlist id, category]`` pairs as a set."""
    if not isinstance(value, (list, tuple)):
        return frozenset()
    return frozenset((row[0], row[1]) for row in value
                     if isinstance(row, (list, tuple)) and len(row) == 2
                     and all(isinstance(part, str) for part in row))


def visible_channels(channels, hidden):
    """``channels`` without the ones in hidden live categories."""
    if not hidden:
        return channels
    return [ch for ch in channels if category_of(ch) not in hidden]


def visible_groups(groups, hidden):
    """``groups`` without hidden live categories; only affected groups are copied."""
    names = {name for scope, name in hidden if scope != VOD_SCOPE}
    if not names.intersection(groups):
        return groups
    result = {}
    for name, channels in groups.items():
        if name in names:
            channels = visible_channels(channels, hidden)
            if not channels:
                continue
        result[name] = channels
    return result


def category_of(channel):
    return str(channel.get("playlist-id") or ""), str(channel.get("group") or _("Uncategorized"))


def adjacent_channel(channels, current, step):
    """The channel ``step`` rows from ``current``, wrapping; None when it is not listed."""
    if not channels or not current:
        return None
    at = next((i for i, ch in enumerate(channels) if ch is current), None)
    if at is None:
        key = favorites.history_key(current)
        name = favorites.display_name(current)
        at = next((i for i, ch in enumerate(channels)
                   if favorites.display_name(ch) == name and favorites.history_key(ch) == key), None)
    return None if at is None else channels[(at + step) % len(channels)]


def refresh_hours(value):
    """Hours between playlist refreshes; 0 refreshes only at start."""
    if type(value) not in (int, float) or not 0 <= value <= MAX_REFRESH_HOURS:
        return DEFAULT_REFRESH_HOURS
    return int(value)


def guide_shift(shifts, source_key):
    """Whole minutes to move one guide source by; anything malformed is no shift."""
    value = shifts.get(source_key) if isinstance(shifts, dict) else None
    if type(value) is not int or abs(value) > MAX_GUIDE_SHIFT_MINUTES:
        return 0
    return value


def shift_utc(stamp, minutes):
    """Move a ``YYYYMMDDHHMMSS`` stamp; None stays None."""
    if not stamp or not minutes:
        return stamp
    try:
        moved = datetime.datetime.strptime(stamp, "%Y%m%d%H%M%S") + datetime.timedelta(minutes=minutes)
    except (ValueError, OverflowError):
        return None
    return "%04d%02d%02d%02d%02d%02d" % moved.timetuple()[:6]


def media_details(title, payload):
    """A readable report from Xtream's get_vod_info or get_series_info answer."""
    payload = payload if isinstance(payload, dict) else {}
    info = payload.get("info")
    info = info if isinstance(info, dict) else {}

    def text(*keys):
        for key in keys:
            value = info.get(key)
            if isinstance(value, (list, tuple)):
                value = ", ".join(str(part) for part in value if part)
            if isinstance(value, (str, int, float)) and not isinstance(value, bool):
                value = html.unescape(str(value)).strip()
                if value and value not in ("0", "0.0", "N/A", "null"):
                    return value
        return ""

    lines = [title]
    for label, value in ((_("Genre"), text("genre")),
                         (_("Released"), text("releasedate", "releaseDate", "release_date")),
                         (_("Duration"), text("duration")),
                         (_("Rating"), text("rating")),
                         (_("Director"), text("director")),
                         (_("Starring"), text("cast", "actors"))):
        if value:
            lines.append(f"{label}: {value}")
    lines.append(text("plot", "description", "overview") or _("The provider gave no description."))
    return "\n\n".join(lines)


def stream_details(title, state, tracks, buffer_seconds=None):
    """A readable report of what the built-in player is decoding.

    ``tracks`` are ``(kind, codec, values)`` with kind "video", "audio" or "text".
    """
    lines = [title, f"{_('Status')}: {state}"]
    for kind, codec, values in tracks:
        parts = [codec] if codec else []
        if kind == "video":
            if values.get("width") and values.get("height"):
                parts.append(f"{values['width']} x {values['height']}")
            if values.get("fps"):
                parts.append(_("{number} frames per second").format(number=f"{values['fps']:g}"))
            label = _("Video")
        elif kind == "audio":
            if values.get("channels"):
                parts.append(_("{number} audio channels").format(number=values["channels"]))
            if values.get("rate"):
                parts.append(f"{values['rate']} Hz")
            label = _("Audio")
        else:
            label = _("Subtitles")
        if values.get("language"):
            parts.append(values["language"])
        lines.append(f"{label}: {', '.join(parts) or _('Unknown')}")
    if not tracks:
        lines.append(_("The stream has not reported its tracks yet."))
    if buffer_seconds:
        lines.append(f"{_('Buffer')}: {buffer_seconds:g} s")
    return "\n".join(lines)
