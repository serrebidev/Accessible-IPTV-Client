"""Lightweight gettext-based internationalization for Accessible IPTV Client.

Design goals:
- Zero third-party dependencies at runtime (standard-library :mod:`gettext` only).
- A single translation function exposed as the conventional ``_()`` builtin so the
  rest of the codebase can call ``_("Some text")`` without importing anything.
- Automatic language selection from the operating system, with a manual override
  stored in the app config, and English as the always-available fallback.

The translation function is a thin wrapper that consults the *currently active*
catalogue on every call, so switching languages at runtime (or at startup, once
the config is known) takes effect without re-importing modules.

We deliberately do **not** call :func:`wx.Locale` / change the process C locale:
that would flip ``LC_NUMERIC`` and can silently break float parsing (buffer
seconds, Mbps) and the ``2.5``-style numbers we feed to libVLC options. Only the
application's own strings are translated, via gettext.
"""

from __future__ import annotations

import builtins
import gettext as _gettext
import os
import sys
import logging

LOG = logging.getLogger(__name__)

# gettext domain -> locale/<lang>/LC_MESSAGES/iptvclient.mo
DOMAIN = "iptvclient"
# Release-note bullets (see release_notes.py). A separate domain so translations
# can lag behind a release without failing the completeness tests.
NOTES_DOMAIN = "release_notes"
LANG_AUTO = "auto"

# (code, native display label) shown in the Options > Language selector.
# Language names are shown as endonyms; only "Automatic" is itself translatable.
_LANGUAGE_LABELS = [
    (LANG_AUTO, "Automatic"),
    ("en", "English"),
    ("es", "Español (Spanish)"),
    ("ar", "العربية (Arabic)"),
    ("pt", "Português – Brasil (Portuguese)"),
    ("fr", "Français (French)"),
    ("de", "Deutsch (German)"),
    ("ru", "Русский (Russian)"),
    ("tr", "Türkçe (Turkish)"),
    ("it", "Italiano (Italian)"),
    ("pl", "Polski (Polish)"),
    ("hi", "हिन्दी (Hindi)"),
    ("zh", "中文（简体） (Chinese, Simplified)"),
    ("ja", "日本語 (Japanese)"),
    ("hu", "Magyar (Hungarian)"),
    ("uk", "Українська (Ukrainian)"),
]

# Languages we actually ship a compiled catalogue for (source language is English).
SHIPPED_CATALOGS = ("es", "ar", "pt", "fr", "de", "ru", "tr", "it", "pl", "hi", "zh", "ja", "hu", "uk")

_translation: _gettext.NullTranslations = _gettext.NullTranslations()
_notes_translation: _gettext.NullTranslations = _gettext.NullTranslations()
_active_code: str = LANG_AUTO


def locale_dir() -> str:
    """Absolute path to the bundled ``locale`` directory (frozen or source tree)."""
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", None) or os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "locale")


def available_languages():
    """Return ``[(code, label), ...]`` for building the language menu."""
    return list(_LANGUAGE_LABELS)


def detect_system_language() -> str:
    """Best-effort two-letter code for the OS UI language. Defaults to ``"en"``."""
    # 1) Windows: the actual user UI language. The POSIX variables are read
    # only off Windows: a Git Bash or MSYS shell sets LANG, and that would
    # put a Hungarian Windows into English.
    if sys.platform.startswith("win"):
        try:
            import ctypes

            lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            # LOCALE_SNAME (0x5C) returns the ISO 639 language name (e.g. "en-US")
            # directly, unlike the incomplete locale.windows_locale alias table.
            buf = ctypes.create_unicode_buffer(85)
            n = ctypes.windll.kernel32.GetLocaleInfoW(lcid, 0x5C, buf, len(buf))
            if n > 0 and buf.value:
                return buf.value.replace("-", "_").split("_")[0].lower()
        except Exception:
            LOG.debug("detect_system_language: ignored exception", exc_info=True)
    else:
        # 2) Environment variables (Linux/macOS, or an explicit override).
        for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
            raw = os.environ.get(var)
            if raw:
                token = raw.split(":")[0].split(".")[0].split("@")[0].strip()
                if token:
                    return token.replace("-", "_").split("_")[0].lower()
    # 3) Generic default locale (deprecated API; guarded + warning-suppressed).
    try:
        import locale as _locale
        import warnings

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            loc = _locale.getdefaultlocale()[0]
        if loc:
            return loc.replace("-", "_").split("_")[0].lower()
    except Exception:
        LOG.debug("detect_system_language: ignored exception", exc_info=True)
    return "en"


def _resolve_candidates(lang_code: str):
    """Map a stored preference to a gettext language list, or ``None`` for source English."""
    # A hand-edited config must not crash the startup: the value is whatever
    # the file says, so it is coerced rather than trusted.
    code = str(lang_code or LANG_AUTO).strip().lower()
    if code in ("", LANG_AUTO, "automatic", "system", "default"):
        resolved = detect_system_language()
    else:
        resolved = code
    if not resolved or resolved == "en":
        return None  # Source strings are already English.
    # Always allow English as the final fallback within the catalogue chain.
    return [resolved, "en"]


def set_language(lang_code: str) -> str:
    """Activate ``lang_code`` ("auto"/"en"/"hu"/...). Returns the stored preference code."""
    global _translation, _notes_translation, _active_code
    # A hand-edited config must not crash the startup: the value is whatever
    # the file says, so it is coerced rather than trusted.
    code = str(lang_code or LANG_AUTO).strip().lower()
    if code in ("", "automatic", "system", "default"):
        code = LANG_AUTO
    _active_code = code
    candidates = _resolve_candidates(code)
    _translation = _load_catalogue(DOMAIN, candidates)
    _notes_translation = _load_catalogue(NOTES_DOMAIN, candidates)
    return _active_code


def _load_catalogue(domain, candidates):
    if not candidates:
        return _gettext.NullTranslations()
    try:
        return _gettext.translation(domain, locale_dir(), languages=candidates, fallback=True)
    except Exception:
        return _gettext.NullTranslations()


def get_language() -> str:
    """Return the stored language preference code ("auto"/"en"/"hu"/...)."""
    return _active_code


def resolved_language() -> str:
    """Two-letter code of the language actually in use ("auto" resolved; "en" for English)."""
    candidates = _resolve_candidates(_active_code)
    return candidates[0] if candidates else "en"


def gettext(message: str) -> str:
    """Translate ``message`` using the active catalogue (falls back to the source text)."""
    return _translation.gettext(message)


def notes_gettext(message: str) -> str:
    """Translate a release-note bullet; untranslated bullets stay English."""
    return _notes_translation.gettext(message)


def ngettext(singular: str, plural: str, n: int) -> str:
    """Plural-aware translation using the active catalogue."""
    return _translation.ngettext(singular, plural, n)


def N_(message: str) -> str:
    """Mark ``message`` for extraction without translating it here.

    Used for strings that are stored or compared as stable English keys (config
    values, table lookups) and only translated later at display time via ``_()``.
    Returning the source text unchanged keeps the key stable; the extractor still
    records the string so translators see it.
    """
    return message


def init_from_config(config) -> str:
    """Activate the language stored under the config ``"language"`` key (default auto)."""
    try:
        pref = (config or {}).get("language", LANG_AUTO)
    except Exception:
        pref = LANG_AUTO
    return set_language(pref)


def install() -> None:
    """Expose ``_()``, ``ngettext()`` and ``N_()`` as builtins (mirrors :func:`gettext.install`)."""
    builtins.__dict__["_"] = gettext
    builtins.__dict__["ngettext"] = ngettext
    builtins.__dict__["N_"] = N_


# Importing this module makes ``_()`` available everywhere immediately (as a no-op
# pass-through until a real catalogue is activated via set_language/init_from_config).
install()
