"""Favorite channels for Accessible IPTV Client.

GUI-free so the identity rules can be tested headlessly. The GUI keeps the set of
favorite keys in ``iptvclient.conf`` under ``favorites`` and asks this module which
playlist entries those keys refer to.

The key has to survive a playlist reload, and that rules out the resolved stream URL:
Xtream and Stalker hand out a fresh, credential-bearing URL every time a channel is
resolved, and those URLs must not be written into the config file either. So the key is
built from the identifying metadata a provider does keep stable across refreshes --
provider type/id, the numeric stream id, the XMLTV id -- and falls back to the display
name for plain M3U playlists that carry nothing else. Two entries with the same name in
different categories therefore share one favorite, which is what a user marking "BBC
One" means anyway.

The public functions take ``object`` rather than a channel type on purpose: they are
fed both playlist entries and whatever a hand-edited config file happened to contain,
and junk has to come back as "no key" instead of an exception.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from typing import Iterable, List, Optional, Sequence, Set, Tuple, TypeVar

# Sentinel category key, handled like the existing "All Channels" one: stored and
# compared in English, translated only where it is displayed.
FAVORITES_GROUP = "Favorites"

ChannelT = TypeVar("ChannelT")


def display_name(channel: object) -> str:
    """The name a channel is listed under (same precedence as the channel list)."""
    if not isinstance(channel, dict):
        return ""
    for field in ("name", "tvg-name", "tvg_name", "tvg-id", "tvg_id"):
        value = channel.get(field)
        if value:
            return str(value).strip()
    return ""


def legacy_channel_key(channel: object) -> str:
    """The original display-metadata key used by older saved records."""
    if not isinstance(channel, dict):
        return ""
    parts = [
        channel.get("provider-type"),
        channel.get("provider-id"),
        channel.get("stream-id") or channel.get("stream_id"),
        channel.get("tvg-id") or channel.get("tvg_id"),
        display_name(channel),
    ]
    cleaned = [str(part).strip() for part in parts if part is not None and str(part).strip()]
    return "|".join(_escape_key_part(part) for part in cleaned)


def portal_identity(channel):
    if not isinstance(channel, dict) or channel.get('provider-type') != 'stalker' or not channel.get('provider-id'):
        return None
    data = channel.get('provider-data') or {}
    if not isinstance(data, dict) or not data.get('cmd'):
        return None
    identifier = data.get('id')
    return ('stalker', str(channel['provider-id']), 'id', str(identifier)) if identifier not in (None, '') else (
        'stalker', str(channel['provider-id']), 'cmd', str(data['cmd']))


def channel_key(channel: object) -> str:
    """Use a stable portal identity whenever the row carries one."""
    portal = portal_identity(channel)
    if portal:
        return "stalker:" + hashlib.sha256(json.dumps(portal).encode()).hexdigest()
    return legacy_channel_key(channel)


def resolve_legacy_keys(keys, channels):
    """Upgrade only Stalker keys with one unambiguous current destination."""
    wanted = {key for key in keys if key.startswith("stalker|")}
    if not wanted:
        return keys
    matches = {}
    for channel in channels:
        if channel.get("provider-type") != "stalker":
            continue
        old = legacy_channel_key(channel)
        if old in wanted:
            key = channel_key(channel)
            if matches.setdefault(old, key) != key:
                matches[old] = None
    return list(dict.fromkeys(matches.get(key) or key for key in keys))


def history_key(channel):
    """Qualify ordinary M3U entries without changing default favourite keys."""
    return _history_key(channel, channel_key(channel))


def _history_key(channel, key):
    if not key or channel.get("provider-id") or not channel.get("playlist-id"):
        return key
    return "m3u-history:" + _history_source(str(channel['playlist-id'])) + ":" + key


@lru_cache(maxsize=128)
def _history_source(source):
    return hashlib.sha256(source.encode()).hexdigest()


def history_channels(keys, channels):
    wanted = set(keys)
    if not wanted:
        return []
    legacy_names = {key.split(':', 2)[-1] if key.startswith('m3u-history:') else key for key in keys}
    matches = {}
    for ch in channels:
        if not isinstance(ch, dict):
            continue
        if ch.get("provider-type") == "stalker":
            old, current = legacy_channel_key(ch), channel_key(ch)
        else:
            old = channel_key(ch)
            if old not in legacy_names:
                continue
            current = _history_key(ch, old)
        for key in {old, current} & wanted:
            previous = matches.setdefault(key, ch)
            if previous is not None and (history_key(previous) != current or
                    (not current.startswith("stalker:") and previous.get("url") != ch.get("url"))):
                matches[key] = None
    result, seen = [], set()
    for key in keys:
        ch = matches.get(key)
        if ch is not None and id(ch) not in seen:
            result.append(ch)
            seen.add(id(ch))
    return result


def history_labels(channels, aliases):
    from collections import Counter
    from i18n import gettext as _
    names = [display_name(ch) or _("IPTV Stream") for ch in channels]
    counts = Counter(n.casefold() for n in names)
    sources = {}
    for i, (name, ch) in enumerate(zip(names, channels)):
        if counts[name.casefold()] > 1:
            source = ch.get("provider-id") or ch.get("playlist-id")
            number = sources.setdefault(source, len(sources) + 1)
            label = aliases.get(source) or _("Source {number}").format(number=number)
            names[i] = f"{name} — {label}"
    repeated_labels = Counter(label.casefold() for label in names)
    for i, (label, ch) in enumerate(zip(names, channels)):
        if repeated_labels[label.casefold()] > 1:
            source = ch.get("provider-id") or ch.get("playlist-id")
            number = sources.setdefault(source, len(sources) + 1)
            number_label = _("Source {number}").format(number=number)
            names[i] = f"{label} ({number_label})"
    repeated_labels = Counter(label.casefold() for label in names)
    variants = Counter()
    for i, label in enumerate(names):
        folded = label.casefold()
        if repeated_labels[folded] > 1:
            variants[folded] += 1
            number_label = _("Variant {number}").format(number=variants[folded])
            names[i] = f"{label} — {number_label}"
    return names


def _escape_key_part(part: str) -> str:
    """Keep the separator out of a field: playlists do name channels "A|B"."""
    return part.replace("\\", "\\\\").replace("|", "\\|")


def normalize(values: Optional[Iterable[object]]) -> List[str]:
    """Coerce a stored ``favorites`` value into an ordered, duplicate-free key list."""
    if not values or isinstance(values, (str, bytes)):
        return []
    out: List[str] = []
    seen: Set[str] = set()
    for value in values:
        if not isinstance(value, str):
            continue
        key = value.strip()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(key)
    return out


def filter_channels(channels: Sequence[ChannelT], keys: Iterable[str]) -> List[ChannelT]:
    """The favorited channels, in playlist order.

    Playlist order rather than the order they were favorited in: the list is rebuilt
    from the playlist on every load, and a stable, predictable order matters more for
    keyboard navigation than remembering when each channel was starred.
    """
    wanted = {key for key in keys if key}
    if not wanted or not channels:
        return []
    return [ch for ch in channels if channel_key(ch) in wanted]


def toggle(keys: Iterable[str], channel: object, *, channels=()) -> Tuple[List[str], bool]:
    """Add or remove ``channel``. Returns (new key list, whether it is now a favorite)."""
    key = channel_key(channel)
    current = normalize(keys)
    if not key:
        return current, False
    remove = {key}
    if key.startswith("stalker:"):
        old = legacy_channel_key(channel)
        if old in current and resolve_legacy_keys([old], channels) == [key]:
            remove.add(old)
    if remove.intersection(current):
        return [existing for existing in current if existing not in remove], False
    return current + [key], True
