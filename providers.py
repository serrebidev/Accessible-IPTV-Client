import json
import time
import uuid
import urllib.parse
import urllib.request
import threading
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from i18n import gettext as _


DEFAULT_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"


class ProviderError(RuntimeError):
    """Raised when a provider fails to return a playlist."""


_PORTAL_FILENAMES = (
    "portal.php", "load.php", "get.php", "xmltv.php",
    "player_api.php", "panel_api.php", "api.php",
)


def _normalize_base_url(url: str) -> str:
    url = url.strip()
    if not url:
        return url
    parsed = urllib.parse.urlparse(url)
    if not parsed.scheme:
        url = "http://" + url
        parsed = urllib.parse.urlparse(url)
    # Strip any userinfo (http://user:pass@host) so credentials never round-trip
    # into the rebuilt base URL.
    host = parsed.hostname or ""
    if ":" in host:
        host = "[" + host + "]"
    if parsed.port:
        host = "{host}:{port}".format(host=host, port=parsed.port)
    path = parsed.path or ""
    if path and path != "/":
        filename = path.rsplit("/", 1)[-1].lower()
        if filename in _PORTAL_FILENAMES:
            path = path.rsplit("/", 1)[0]
    rebuilt = urllib.parse.urlunparse((
        parsed.scheme,
        host,
        path.rstrip('/'),
        '',
        '',
        ''
    ))
    return rebuilt.rstrip('/')


@dataclass
class XtreamCodesConfig:
    base_url: str
    username: str
    password: str
    stream_type: str = "m3u_plus"
    output: str = "ts"
    name: Optional[str] = None
    auto_epg: bool = True
    provider_id: Optional[str] = None
    user_agent: str = DEFAULT_UA


class XtreamCodesClient:
    def __init__(self, cfg: XtreamCodesConfig):
        self.cfg = cfg
        self._base = _normalize_base_url(cfg.base_url)

    def playlist_url(self) -> str:
        params = urllib.parse.urlencode({
            "username": self.cfg.username,
            "password": self.cfg.password,
            "type": self.cfg.stream_type or "m3u_plus",
            "output": self.cfg.output or "ts"
        })
        return f"{self._base}/get.php?{params}"

    def epg_urls(self) -> List[str]:
        if not self.cfg.auto_epg:
            return []
        params = urllib.parse.urlencode({
            "username": self.cfg.username,
            "password": self.cfg.password,
        })
        return [f"{self._base}/xmltv.php?{params}"]

    def fetch_playlist(self, timeout: int = 60) -> str:
        url = self.playlist_url()
        req = urllib.request.Request(url, headers={"User-Agent": self.cfg.user_agent})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as err:
            raise ProviderError(_("Could not reach the Xtream server: {error}").format(error=err)) from err
        try:
            # utf-8-sig: a playlist that starts with a byte order mark would
            # otherwise open with a garbage first channel.
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("latin-1", "ignore")
        # A wrong or expired password answers with HTTP 200 and a body that is
        # not a playlist. Loading it as an empty one leaves the user with no
        # channels and no message at all.
        if "#EXTM3U" not in text[:4096]:
            raise ProviderError(_("Authentication failed – the server rejected these credentials"))
        return text

    # ------------------------------------------------------------------ #
    # player_api.php (structured VOD / Series browsing)
    #
    # The get.php m3u_plus feed above returns a flat, mixed channel list. The
    # player_api endpoints instead expose movies and series as a browsable
    # catalogue with categories, and — crucially — let series episodes be
    # loaded lazily per series (get_series_info) so we never enumerate every
    # episode of every show up front.
    # ------------------------------------------------------------------ #
    def _player_api_url(self, action: Optional[str] = None, extra: Optional[Dict[str, str]] = None) -> str:
        params: Dict[str, str] = {
            "username": self.cfg.username,
            "password": self.cfg.password,
        }
        if action:
            params["action"] = action
        if extra:
            for k, v in extra.items():
                if v is not None:
                    params[k] = v
        return f"{self._base}/player_api.php?{urllib.parse.urlencode(params)}"

    def _player_api(self, action: Optional[str] = None, extra: Optional[Dict[str, str]] = None, timeout: int = 30):
        url = self._player_api_url(action, extra)
        req = urllib.request.Request(url, headers={"User-Agent": self.cfg.user_agent})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as err:
            raise ProviderError(_("Could not reach the Xtream server: {error}").format(error=err)) from err
        try:
            # utf-8-sig: a JSON body may start with a byte order mark.
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("latin-1", "ignore")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            raise ProviderError(_("Invalid response from Xtream player API"))

    def get_account_info(self, timeout: int = 20) -> Dict:
        """Return the raw ``player_api.php`` authentication payload.

        Called with no ``action``, player_api answers with ``user_info``
        (auth flag, status, expiry, trial flag, connection counts) and
        ``server_info``. It is the only Xtream endpoint that reports
        subscription state, and it is also the cheapest possible auth check —
        no playlist download involved.
        """
        data = self._player_api(None, timeout=timeout)
        if not isinstance(data, dict):
            raise ProviderError(_("Unexpected account response from the Xtream server"))
        return data

    def get_vod_categories(self, timeout: int = 30) -> List[Dict]:
        data = self._player_api("get_vod_categories", timeout=timeout)
        return self._catalogue_list(data)

    def get_vod_streams(self, category_id: Optional[str] = None, timeout: int = 60) -> List[Dict]:
        extra = {"category_id": str(category_id)} if category_id is not None else None
        data = self._player_api("get_vod_streams", extra, timeout=timeout)
        return self._catalogue_list(data)

    def get_series_categories(self, timeout: int = 30) -> List[Dict]:
        data = self._player_api("get_series_categories", timeout=timeout)
        return self._catalogue_list(data)

    def get_series(self, category_id: Optional[str] = None, timeout: int = 60) -> List[Dict]:
        extra = {"category_id": str(category_id)} if category_id is not None else None
        data = self._player_api("get_series", extra, timeout=timeout)
        return self._catalogue_list(data)

    @staticmethod
    def _catalogue_list(data):
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get('user_info'), dict):
            if str(data['user_info'].get('auth')) == '0':
                raise ProviderError(_("Authentication failed – the server rejected these credentials"))
        raise ProviderError(_("Invalid response from Xtream player API"))

    def get_series_info(self, series_id, timeout: int = 30) -> Dict:
        extra = {"series_id": str(series_id)}
        data = self._player_api("get_series_info", extra, timeout=timeout)
        return data if isinstance(data, dict) else {}

    def get_vod_info(self, vod_id, timeout: int = 30) -> Dict:
        data = self._player_api("get_vod_info", {"vod_id": str(vod_id)}, timeout=timeout)
        return data if isinstance(data, dict) else {}

    def vod_stream_url(self, stream_id, ext: str = "mp4") -> str:
        ext = (ext or "mp4").lstrip(".")
        user = urllib.parse.quote(self.cfg.username, safe="")
        pw = urllib.parse.quote(self.cfg.password, safe="")
        return f"{self._base}/movie/{user}/{pw}/{stream_id}.{ext}"

    def series_stream_url(self, episode_id, ext: str = "mp4") -> str:
        ext = (ext or "mp4").lstrip(".")
        user = urllib.parse.quote(self.cfg.username, safe="")
        pw = urllib.parse.quote(self.cfg.password, safe="")
        return f"{self._base}/series/{user}/{pw}/{episode_id}.{ext}"

    def describe(self) -> str:
        label = self.cfg.name or urllib.parse.urlparse(self._base).netloc
        return f"Xtream Codes ({label})"


@dataclass
class StalkerPortalConfig:
    base_url: str
    mac: str
    username: str = ""
    password: str = ""
    name: Optional[str] = None
    auto_epg: bool = True
    provider_id: Optional[str] = None
    user_agent: str = "Mozilla/5.0 (QtEmbedded; U; Linux; C) AppleWebKit/535.21 (KHTML, like Gecko) MAG250 stbapp Safari/535.21"
    profile_user_agent: str = "Model: MAG420; Link: WiFi"
    timezone: str = "UTC"


def _portal_js(payload) -> dict:
    """The portal's "js" object, or an empty one.

    A rejected request answers with a null "js", and reading through it
    raised AttributeError instead of the provider error the caller expects.
    """
    js = payload.get("js") if isinstance(payload, dict) else None
    return js if isinstance(js, dict) else {}


class StalkerPortalClient:
    """
    Minimal Stalker/Ministra portal client that performs the MAG-style handshake
    and exposes channel metadata for live/archived playback.
    """

    def __init__(self, cfg: StalkerPortalConfig):
        self.cfg = cfg
        self._base = _normalize_base_url(cfg.base_url)
        self._portal_endpoint = self._derive_portal_endpoint()
        self._token: Optional[str] = None
        self._token_issued: float = 0.0
        # Reentrant: _ensure_token holds this lock across _portal_call, and
        # that call takes it again on a 401/403. A plain Lock deadlocked
        # there, so a rejected portal token hung the thread forever.
        self._token_lock = threading.RLock()
        self._opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())

    def _derive_portal_endpoint(self) -> str:
        # Support either /portal.php or /server/load.php style deployments.
        if self.cfg.base_url.strip().lower().endswith("portal.php"):
            return self.cfg.base_url.strip()
        if self.cfg.base_url.strip().lower().endswith("load.php"):
            return self.cfg.base_url.strip()
        # default: append portal.php relative to base directory
        base = _normalize_base_url(self.cfg.base_url)
        return f"{base}/portal.php"

    def _headers(self, include_token: bool = True) -> Dict[str, str]:
        headers = {
            "User-Agent": self.cfg.user_agent,
            "Accept": "application/json",
            "Connection": "keep-alive",
            "X-User-Agent": self.cfg.profile_user_agent,
            "Referer": f"{self._base}/c/",
            "Cookie": f"stb_lang=en; timezone={self.cfg.timezone}; mac={self.cfg.mac}"
        }
        if include_token and self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def _portal_call(self, params: Dict[str, str], include_token: bool = True, timeout: int = 30) -> Dict:
        query = urllib.parse.urlencode(params)
        url = f"{self._portal_endpoint}?{query}"
        req = urllib.request.Request(url, headers=self._headers(include_token=include_token))
        try:
            with self._opener.open(req, timeout=timeout) as resp:
                raw = resp.read()
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as err:
            status = getattr(err, "code", None)
            if status in (401, 403):
                # The portal dropped or expired the token. Forgetting it costs
                # one handshake; keeping it leaves every later call - playlist,
                # stream, catch-up, account info - failing with 401 until the
                # cache expires, which is 25 minutes away.
                with self._token_lock:
                    self._token = None
            raise ProviderError(_("Could not reach the portal: {error}").format(error=err)) from err
        text = raw.decode("utf-8", "ignore")
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            import logging
            logging.getLogger("EPG.providers").debug("Portal returned non-JSON body: %r", text[:500])
            raise ProviderError(_("Invalid response from portal"))
        if not isinstance(data, dict):
            raise ProviderError(_("Invalid response from portal"))
        return data

    def _ensure_token(self):
        # Serialize refreshes: this client is shared across background resolve threads,
        # and overlapping handshake/login round-trips can interleave token writes.
        with self._token_lock:
            now = time.time()
            if self._token and (now - self._token_issued) < 60 * 25:
                return
            # Step 1: handshake to get temporary token
            data = self._portal_call({
                "type": "stb",
                "action": "handshake",
                "token": "",
                "prehash": "0",
                "JsHttpRequest": "1-xml"
            }, include_token=False)
            token = data.get("token") or _portal_js(data).get("token")
            if not token:
                raise ProviderError(_("Portal handshake failed: no token returned"))
            self._token = token
            self._token_issued = now
            # Many Stalker/Ministra portals authenticate solely through the MAC
            # cookie and the handshake token.  Only perform the optional portal
            # login when the user supplied at least one credential field.
            if self.cfg.username or self.cfg.password:
                try:
                    auth = self._portal_call({
                        "type": "stb",
                        "action": "login",
                        "login": self.cfg.username,
                        "password": self.cfg.password,
                        "JsHttpRequest": "1-xml"
                    })
                except ProviderError:
                    # A token that never logged in must not pass for a session
                    # for the next 25 minutes.
                    self._token = None
                    raise
                new_token = auth.get("token") or _portal_js(auth).get("token")
                if new_token:
                    self._token = new_token
                    self._token_issued = time.time()

    def fetch_channels(self) -> Tuple[List[Dict], List[str]]:
        self._ensure_token()
        payload = self._portal_call({
            "type": "itv",
            "action": "get_all_channels",
            "include": "genres",
            "force_ch_link_check": "1",
            "JsHttpRequest": "1-xml"
        })
        data = _portal_js(payload).get("data") or []
        channels: List[Dict] = []
        for row in data:
            if not isinstance(row, dict):
                continue
            name = str(row.get("name") or row.get("tv_genre_title") or "").strip()
            cmd = row.get("cmd")
            if not name or not isinstance(cmd, str) or not cmd.strip():
                continue
            group = str(row.get("tv_genre_title") or row.get("tv_genre_id") or "Stalker")
            channel = {
                "name": name,
                "group": group,
                "url": "",  # resolved on demand
                "number": row.get("number"),
                "tvg-id": row.get("epg_id", ""),
                "tvg-name": row.get("display_name", name),
                "provider-type": "stalker",
                "provider-data": {
                    "cmd": cmd,
                    "use_http_tmp_link": row.get("use_http_tmp_link", 0),
                    "id": row.get("id"),
                    "number": row.get("number"),
                    "allow_timeshift": row.get("allow_timeshift", 0),
                    "archive": row.get("archive", 0)
                }
            }
            if self.cfg.provider_id:
                channel["provider-id"] = self.cfg.provider_id
            if row.get("tv_archive_duration"):
                channel["catchup-days"] = row.get("tv_archive_duration")
            if row.get("allow_timeshift") or row.get("archive"):
                channel["catchup"] = "stalker"
            channels.append(channel)
        epg_urls: List[str] = []
        if self.cfg.auto_epg:
            # Stalker portals expose XMLTV at /portal.php?type=itv&action=get_epg_info&period=...,
            # but many also host XMLTV at /xmltv.php. Provide best-effort default.
            epg_urls.append(f"{self._base}/xmltv.php")
        return channels, epg_urls

    def get_account_info(self, timeout: int = 30) -> Dict:
        """Return the portal's subscription record for this MAC/login.

        Ministra/Stalker exposes it as ``type=account_info&action=get_main_info``,
        whose ``js`` object carries the tariff plan, end date and balance. Field
        naming varies between panel builds, so callers must treat every key as
        optional.
        """
        self._ensure_token()
        payload = self._portal_call({
            "type": "account_info",
            "action": "get_main_info",
            "JsHttpRequest": "1-xml"
        }, timeout=timeout)
        data = payload.get("js")
        if not isinstance(data, dict):
            raise ProviderError(_("Portal did not return account information"))
        return data

    def resolve_stream(self, provider_data: Dict, timeout: int = 30) -> str:
        self._ensure_token()
        cmd = provider_data.get("cmd")
        if not cmd:
            raise ProviderError(_("Channel missing command reference"))
        params = {
            "type": "itv",
            "action": "create_link",
            "cmd": cmd,
            "JsHttpRequest": "1-xml"
        }
        payload = self._portal_call(params, timeout=timeout)
        link = _portal_js(payload).get("cmd") or payload.get("cmd")
        if not link:
            raise ProviderError(_("Portal did not return stream URL"))
        # Responses are usually prefixed with ffmpeg/auto tokens. Strip them while keeping the actual URL.
        for prefix in ("ffmpeg ", "auto "):
            if link.startswith(prefix):
                link = link[len(prefix):]
        return link

    def resolve_catchup(self, provider_data: Dict, start: str, duration: int) -> str:
        self._ensure_token()
        cmd = provider_data.get("cmd")
        if not cmd:
            raise ProviderError(_("Channel missing command reference"))
        params = {
            "type": "itv",
            "action": "create_link",
            "cmd": cmd,
            "JsHttpRequest": "1-xml",
            "download": "0",
            "save": "0",
            "series": "1",
            "forced_storage": "0",
            "start": start,
            "duration": str(duration)
        }
        payload = self._portal_call(params)
        link = _portal_js(payload).get("cmd") or payload.get("cmd")
        if not link:
            raise ProviderError(_("Portal did not provide catch-up link"))
        for prefix in ("ffmpeg ", "auto "):
            if link.startswith(prefix):
                link = link[len(prefix):]
        return link

    def describe(self) -> str:
        label = self.cfg.name or urllib.parse.urlparse(self._base).netloc
        return f"Stalker Portal ({label})"


def generate_provider_id() -> str:
    return uuid.uuid4().hex
