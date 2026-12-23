
import errno
import http.server
import socketserver
import threading
import re
import urllib.error
import urllib.request
import urllib.parse
import socket
import logging
import json
import base64
import subprocess
import tempfile
import shutil
import os
import time
import hashlib
import secrets
import collections
from i18n import gettext as _

import sys

LOG = logging.getLogger(__name__)

_DEFAULT_UPSTREAM_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
)
_REAL_HLS_PLAYLIST_WAIT_SECONDS = 8
# A gateway session holds the channel's request headers, so one that nothing
# uses for half an hour is dropped.
_GATEWAY_SESSION_TTL_S = 30 * 60
_HLS_PLAYLIST_EXTENDED_WAIT_SECONDS = 4
_HLS_UPSTREAM_READ_TIMEOUT_SECONDS = 30
_HLS_UPSTREAM_MAX_STARTUP_ATTEMPTS = 3
_HLS_UPSTREAM_STARTUP_RETRY_DELAY_SECONDS = 1.0
_HLS_SEGMENT_SECONDS = 2
_HLS_PLAYLIST_SEGMENT_COUNT = 8
_HLS_RETAINED_SEGMENT_COUNT = 180
_HLS_SEGMENT_CLEANUP_INTERVAL_SECONDS = 15
_HLS_MIN_READY_SEGMENTS = 3
_HLS_MIN_READY_DURATION_SECONDS = 5.0
_HLS_MIN_STABLE_START_SEGMENT_BYTES = 128 * 1024
_HLS_STARTUP_SEGMENTS_TO_DROP = 3

_HEADER_NAME_MAP = {
    "user-agent": "User-Agent",
    "ua": "User-Agent",
    "http-user-agent": "User-Agent",
    "referer": "Referer",
    "referrer": "Referer",
    "http-referrer": "Referer",
    "http-referer": "Referer",
    "origin": "Origin",
    "http-origin": "Origin",
    "cookie": "Cookie",
    "http-cookie": "Cookie",
    "authorization": "Authorization",
    "auth": "Authorization",
    "http-authorization": "Authorization",
    "accept": "Accept",
    "http-accept": "Accept",
    "range": "Range",
    "http-range": "Range",
    "host": "Host",
    "http-host": "Host",
    "x-forwarded-for": "X-Forwarded-For",
    "xff": "X-Forwarded-For",
}


def _normalize_header_name(name):
    mapped = _HEADER_NAME_MAP.get(str(name).strip().lower())
    if mapped:
        return mapped
    return "-".join(part.capitalize() for part in str(name).strip().split("-") if part)


def _header_value_to_str(value):
    if value is None:
        return ""
    if isinstance(value, (list, tuple, set)):
        for item in value:
            text = _header_value_to_str(item)
            if text:
                return text
        return ""
    return str(value).strip()


def _set_header(headers, name, value, *, overwrite=True):
    value_text = _header_value_to_str(value)
    if not name or not value_text:
        return
    lower_name = name.lower()
    existing = {key.lower() for key in headers}
    if overwrite or lower_name not in existing:
        headers[name] = value_text


def _iter_extra_headers(value):
    if not value:
        return
    if isinstance(value, str):
        values = [value]
    elif isinstance(value, (list, tuple, set)):
        values = value
    else:
        values = [value]

    for header in values:
        text = str(header).strip()
        if ":" not in text:
            continue
        name, val = text.split(":", 1)
        name = _normalize_header_name(name)
        val = val.strip()
        if name and val:
            yield name, val


def normalize_request_headers(headers=None, *, add_default_user_agent=True):
    """Convert channel metadata headers into urllib-safe string headers."""
    normalized = {}
    if isinstance(headers, dict):
        for key, value in headers.items():
            if str(key).strip().lower() == "_extra":
                continue
            name = _normalize_header_name(key)
            if not name:
                continue
            _set_header(normalized, name, value)

        for name, value in _iter_extra_headers(headers.get("_extra")) or ():
            _set_header(normalized, name, value, overwrite=False)

    if add_default_user_agent and not any(k.lower() == "user-agent" for k in normalized):
        normalized["User-Agent"] = _DEFAULT_UPSTREAM_USER_AGENT
    return normalized


def _segment_number_from_name(filename):
    if not filename.startswith("seg_") or not filename.endswith(".ts"):
        return None
    try:
        return int(filename[4:-3])
    except ValueError:
        return None


def _segment_number_from_uri(uri):
    return _segment_number_from_name(os.path.basename(urllib.parse.urlparse(uri).path))


def _segment_file_size(segment_dir, uri):
    if not segment_dir:
        return None
    filename = os.path.basename(urllib.parse.urlparse(uri).path)
    path = os.path.join(segment_dir, filename)
    try:
        return os.path.getsize(path)
    except OSError:
        return None


def filter_unstable_hls_start(lines, segment_dir, min_segment_bytes=_HLS_MIN_STABLE_START_SEGMENT_BYTES):
    """Drop tiny FFmpeg startup segments that can have incomplete audio metadata."""
    if not segment_dir:
        return list(lines)

    filtered = []
    pending_segment_tags = []
    media_sequence_index = None
    original_media_sequence = None
    current_sequence = None
    stable_sequence = None
    dropping = True
    saw_segment = False

    for raw_line in lines:
        line = str(raw_line).strip()
        if not line:
            continue

        if line.startswith("#EXT-X-MEDIA-SEQUENCE:"):
            media_sequence_index = len(filtered)
            filtered.append(line)
            try:
                original_media_sequence = int(line.split(":", 1)[1])
                current_sequence = original_media_sequence
            except ValueError:
                original_media_sequence = None
                current_sequence = None
            continue

        if line.startswith("#EXTINF:"):
            pending_segment_tags.append(line)
            continue

        if line.startswith("#"):
            if pending_segment_tags:
                pending_segment_tags.append(line)
            else:
                filtered.append(line)
            continue

        size = _segment_file_size(segment_dir, line)
        saw_segment = True
        sequence_offset = (
            current_sequence - original_media_sequence
            if current_sequence is not None and original_media_sequence is not None
            else None
        )
        segment_number = _segment_number_from_uri(line)
        in_startup_window = (
            segment_number is not None
            and segment_number <= _HLS_STARTUP_SEGMENTS_TO_DROP
        ) or (
            segment_number is None
            and original_media_sequence == 1
            and sequence_offset is not None
            and sequence_offset < _HLS_STARTUP_SEGMENTS_TO_DROP
        )
        below_stable_size = size is not None and size < min_segment_bytes
        if dropping and (in_startup_window or below_stable_size):
            pending_segment_tags.clear()
            if current_sequence is not None:
                current_sequence += 1
            continue

        if dropping:
            dropping = False
            stable_sequence = current_sequence or _segment_number_from_uri(line)
        filtered.extend(pending_segment_tags)
        filtered.append(line)
        pending_segment_tags.clear()
        if current_sequence is not None:
            current_sequence += 1

    if dropping:
        if saw_segment:
            if media_sequence_index is not None and current_sequence is not None:
                filtered[media_sequence_index] = f"#EXT-X-MEDIA-SEQUENCE:{current_sequence}"
            return filtered
        return list(lines)

    if stable_sequence is not None:
        if media_sequence_index is not None:
            filtered[media_sequence_index] = f"#EXT-X-MEDIA-SEQUENCE:{stable_sequence}"
        elif original_media_sequence is not None:
            filtered.insert(1, f"#EXT-X-MEDIA-SEQUENCE:{stable_sequence}")

    return filtered


def rewrite_hls_playlist(lines, base_url, segment_dir=None, drop_unstable_start=False):
    """Rewrite FFmpeg HLS segment paths without changing playlist semantics."""
    if drop_unstable_start:
        lines = filter_unstable_hls_start(lines, segment_dir)

    rewritten = []
    saw_header = False
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith("#EXTM3U"):
            if not saw_header:
                rewritten.append("#EXTM3U")
                saw_header = True
            continue
        if line.startswith("#"):
            rewritten.append(line)
            continue
        rewritten.append(urllib.parse.urljoin(base_url, line))

    if not saw_header:
        rewritten.insert(0, "#EXTM3U")
    return "\n".join(rewritten) + "\n"


def hls_playlist_stats(lines):
    media_sequence = None
    first_segment = None
    segment_count = 0
    duration = 0.0
    has_endlist = False
    pending_duration = None

    for raw_line in lines:
        line = str(raw_line).strip()
        if not line:
            continue
        if line.startswith("#EXT-X-MEDIA-SEQUENCE:"):
            try:
                media_sequence = int(line.split(":", 1)[1])
            except ValueError:
                media_sequence = None
            continue
        if line.startswith("#EXTINF:"):
            try:
                pending_duration = float(line.split(":", 1)[1].split(",", 1)[0])
            except ValueError:
                pending_duration = None
            continue
        if line == "#EXT-X-ENDLIST":
            has_endlist = True
            continue
        if line.startswith("#"):
            continue

        if first_segment is None:
            first_segment = line
        segment_count += 1
        if pending_duration is not None:
            duration += pending_duration
        pending_duration = None

    return {
        "media_sequence": media_sequence,
        "first_segment": first_segment,
        "segment_count": segment_count,
        "duration": duration,
        "has_endlist": has_endlist,
    }


def hls_playlist_is_ready(lines, segment_dir=None, require_stable_start=False):
    if require_stable_start:
        lines = filter_unstable_hls_start(lines, segment_dir)
    stats = hls_playlist_stats(lines)
    if stats["has_endlist"] and stats["segment_count"] > 0:
        return True, stats
    ready = (
        stats["segment_count"] >= _HLS_MIN_READY_SEGMENTS
        and stats["duration"] >= _HLS_MIN_READY_DURATION_SECONDS
    )
    return ready, stats


def is_fresh_transcode_profile(profile):
    return str(profile or "").startswith("chromecast")


def _is_upstream_gone(error) -> bool:
    """Whether the upstream answered with an error rather than dropping.

    A live source that ends is reopened at the edge. A session the provider
    answered with 401 or 403 is gone, and reopening that for ever held
    ffmpeg and the provider's stream slot with nothing reported.
    """
    return getattr(error, "code", None) is not None


def get_ffmpeg_path():
    """Resolve ffmpeg path, prioritizing bundled executable in frozen mode."""
    if sys.platform != 'win32':
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            native = os.path.join(sys._MEIPASS, 'ffmpeg')
            if os.path.isfile(native) and os.access(native, os.X_OK):
                return native
        return shutil.which('ffmpeg') or 'ffmpeg'
    # PyInstaller onefile
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        bundled = os.path.join(sys._MEIPASS, 'ffmpeg.exe')
        if os.path.exists(bundled):
            return bundled
            
    # PyInstaller onedir (PyInstaller 6+ puts it in _internal)
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
        internal = os.path.join(base_dir, '_internal', 'ffmpeg.exe')
        if os.path.exists(internal):
            return internal
        # Old layout or user-placed
        adjacent = os.path.join(base_dir, 'ffmpeg.exe')
        if os.path.exists(adjacent):
            return adjacent
    
    # A source run: the ffmpeg next to this file. Never the one in the
    # current directory - Windows resolves the current directory first, so
    # an ffmpeg.exe that happens to sit there would be executed instead,
    # with the user's privileges, on every transcode.
    beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ffmpeg.exe')
    if os.path.exists(beside):
        return beside

    # Then PATH, as an absolute path: a bare name would find the current
    # directory first.
    for directory in os.environ.get('PATH', '').split(os.pathsep):
        if not directory:
            continue
        candidate = os.path.join(directory, 'ffmpeg.exe')
        if os.path.exists(candidate):
            return os.path.abspath(candidate)

    return "ffmpeg"

class HLSConverter:
    def __init__(self, source_url, headers=None, transcode_profile: str = "auto"):
        self.source_url = source_url
        self.headers = normalize_request_headers(headers)
        self.profile = transcode_profile
        self.user_agent = self.headers.get("User-Agent") or _DEFAULT_UPSTREAM_USER_AGENT
        self.temp_dir = tempfile.mkdtemp(prefix="iptv_remux_")
        self.process = None
        self.playlist_path = os.path.join(self.temp_dir, "stream.m3u8")
        self.last_access = time.time()
        self._bytes_pumped = 0
        self._startup_error = None
        self._ffmpeg_stderr_tail = []
        self._state_lock = threading.Lock()
        self.start()

    def _uses_h264_transcode(self):
        return self.profile in {"chromecast_h264", "h264", "transcode"}

    def _build_ffmpeg_command(self):
        cmd = [
            get_ffmpeg_path(), "-hide_banner", "-loglevel", "error",
            "-analyzeduration", "5000000", "-probesize", "5000000",
            "-fflags", "nobuffer+genpts+igndts",
            "-flags", "low_delay",
            "-i", "pipe:0",
            "-map", "0:v?", "-map", "0:a?",
        ]

        if self._uses_h264_transcode():
            cmd.extend([
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-tune", "zerolatency",
                "-pix_fmt", "yuv420p",
                "-profile:v", "high",
                "-level", "4.1",
                "-crf", "23",
                "-maxrate", "6000k",
                "-bufsize", "12000k",
                "-force_key_frames", f"expr:gte(t,n_forced*{_HLS_SEGMENT_SECONDS})",
            ])
            hls_flags = None
        else:
            cmd.extend(["-c:v", "copy"])
            hls_flags = "split_by_time"

        cmd.extend([
            "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "320k", "-ac", "2", "-ar", "44100"
        ])

        cmd.extend([
            "-f", "hls", "-hls_time", str(_HLS_SEGMENT_SECONDS),
            "-hls_list_size", str(_HLS_PLAYLIST_SEGMENT_COUNT),
        ])
        if hls_flags:
            cmd.extend(["-hls_flags", hls_flags])
        cmd.extend([
            "-hls_segment_type", "mpegts", "-flush_packets", "1",
            "-start_number", "1", "-hls_segment_filename", os.path.join(self.temp_dir, "seg_%d.ts"),
            "-mpegts_flags", "pat_pmt_at_beginning",
            self.playlist_path
        ])
        return cmd

    def start(self):
        # Video HLS engine (piped)
        cmd = self._build_ffmpeg_command()
        # Source URL and headers are logged verbatim on purpose: the log exists
        # for troubleshooting, and this is exactly what a failed upstream needs.
        LOG.info(
            "Starting HLS engine for Video (%s) source=%s headers=%s",
            self.profile, self.source_url, dict(self.headers))
        
        creation_flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
        try:
            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=creation_flags
            )

            def _drain_stderr():
                if not self.process or not self.process.stderr:
                    return
                try:
                    for raw_line in self.process.stderr:
                        line = raw_line.decode("utf-8", errors="replace").strip()
                        if line:
                            with self._state_lock:
                                self._ffmpeg_stderr_tail.append(line)
                                self._ffmpeg_stderr_tail = self._ffmpeg_stderr_tail[-8:]
                except Exception:
                    LOG.debug("HLSConverter.start._drain_stderr: ignored exception", exc_info=True)

            threading.Thread(target=_drain_stderr, daemon=True).start()

            def _pump():
                last_error = None
                got_any_data = False
                startup_attempts = 0
                try:
                    while self.process and self.process.poll() is None:
                        if self.process and self.process.poll() is not None:
                            break
                        try:
                            req = urllib.request.Request(self.source_url, headers=self.headers)
                            with _open_upstream(
                                req,
                                timeout=_HLS_UPSTREAM_READ_TIMEOUT_SECONDS
                            ) as resp:
                                response_had_data = False
                                while self.process and self.process.poll() is None:
                                    chunk = resp.read(32768)
                                    if not chunk:
                                        break
                                    response_had_data = True
                                    got_any_data = True
                                    with self._state_lock:
                                        self._bytes_pumped += len(chunk)
                                    try:
                                        self.process.stdin.write(chunk)
                                        self.process.stdin.flush()
                                    except Exception:
                                        return
                            if not got_any_data:
                                startup_attempts += 1
                                if startup_attempts >= _HLS_UPSTREAM_MAX_STARTUP_ATTEMPTS:
                                    break
                                LOG.info(
                                    "HLS upstream did not provide data on startup attempt %s/%s; retrying",
                                    startup_attempts,
                                    _HLS_UPSTREAM_MAX_STARTUP_ATTEMPTS
                                )
                                time.sleep(_HLS_UPSTREAM_STARTUP_RETRY_DELAY_SECONDS)
                                continue
                            if response_had_data and self.process and self.process.poll() is None:
                                LOG.info("HLS upstream response ended; reopening live stream")
                                time.sleep(_HLS_UPSTREAM_STARTUP_RETRY_DELAY_SECONDS)
                                continue
                            break
                        except Exception as e:
                            last_error = e
                            if _is_upstream_gone(e):
                                # The upstream answered with an error: the
                                # session is gone, not a drop. Reopening that
                                # for ever held ffmpeg and the provider's
                                # stream slot with nothing reported.
                                break
                            if got_any_data:
                                LOG.info("HLS upstream read ended; reopening live stream: %s", e)
                                time.sleep(_HLS_UPSTREAM_STARTUP_RETRY_DELAY_SECONDS)
                                continue

                            startup_attempts += 1
                            if startup_attempts >= _HLS_UPSTREAM_MAX_STARTUP_ATTEMPTS:
                                break
                            LOG.info(
                                "HLS upstream did not provide data on startup attempt %s/%s; retrying",
                                startup_attempts,
                                _HLS_UPSTREAM_MAX_STARTUP_ATTEMPTS
                            )
                            time.sleep(_HLS_UPSTREAM_STARTUP_RETRY_DELAY_SECONDS)

                    if not got_any_data and not last_error:
                        with self._state_lock:
                            self._startup_error = "HLS upstream closed before media data was received"
                        LOG.info("HLS upstream closed before media data was received")
                    elif last_error and not got_any_data:
                        with self._state_lock:
                            self._startup_error = str(last_error)
                        LOG.info("HLS upstream startup failed before media data was received: %s", last_error)
                    elif last_error:
                        LOG.info("HLS upstream ended after media data was received: %s", last_error)
                finally:
                    if self.process and self.process.stdin:
                        try: self.process.stdin.close()
                        except:
                            LOG.debug("HLSConverter.start._pump: ignored exception", exc_info=True)
            threading.Thread(target=_pump, daemon=True).start()
            threading.Thread(target=self._cleanup_old_segments, daemon=True).start()
        except Exception as e:
            with self._state_lock:
                self._startup_error = str(e)
            LOG.info("FFmpeg HLS start failed: %s", e)

    def _segment_number(self, filename):
        if not filename.startswith("seg_") or not filename.endswith(".ts"):
            return None
        try:
            return int(filename[4:-3])
        except ValueError:
            return None

    def _cleanup_old_segments_once(self):
        if not os.path.isdir(self.temp_dir):
            return
        segments = []
        try:
            with os.scandir(self.temp_dir) as entries:
                for entry in entries:
                    if not entry.is_file():
                        continue
                    number = self._segment_number(entry.name)
                    if number is not None:
                        segments.append((number, entry.path))
        except OSError:
            return

        if len(segments) <= _HLS_RETAINED_SEGMENT_COUNT:
            return
        segments.sort()
        stale = segments[:-_HLS_RETAINED_SEGMENT_COUNT]
        for _number, path in stale:
            try:
                os.remove(path)
            except OSError:
                LOG.debug("HLSConverter._cleanup_old_segments_once: ignored exception", exc_info=True)

    def _cleanup_old_segments(self):
        while self.is_alive():
            time.sleep(_HLS_SEGMENT_CLEANUP_INTERVAL_SECONDS)
            self._cleanup_old_segments_once()

    def stop(self):
        proc = self.process
        if proc:
            try:
                proc.terminate()
            except Exception:
                LOG.debug("HLSConverter.stop: ignored exception", exc_info=True)
            try:
                proc.wait(timeout=5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    LOG.debug("HLSConverter.stop: ignored exception", exc_info=True)
                try:
                    proc.wait(timeout=2)
                except Exception:
                    LOG.debug("HLSConverter.stop: ignored exception", exc_info=True)
            self.process = None
        if os.path.exists(self.temp_dir):
            try:
                shutil.rmtree(self.temp_dir)
            except Exception:
                LOG.debug("HLSConverter.stop: ignored exception", exc_info=True)

    def is_alive(self): return self.process and self.process.poll() is None
    def touch(self): self.last_access = time.time()
    def has_upstream_data(self):
        with self._state_lock:
            return self._bytes_pumped > 0
    def startup_error(self):
        with self._state_lock:
            return self._startup_error

    def wait_for_playlist(self, timeout=10, extended_timeout=None):
        """Wait for the FFmpeg HLS playlist to become ready.

        Some upstreams (signed redirects, slow CDNs) take longer than the
        base timeout to finish their TLS handshake and emit segments. As
        long as upstream bytes are *still arriving* we extend the deadline
        up to ``extended_timeout`` instead of giving up. This avoids the
        Chromecast-idles-to-ERROR failure mode that happens when the proxy
        returns 503 mid-handshake on a fresh-session profile.
        """
        if extended_timeout is None:
            extended_timeout = max(timeout, _HLS_PLAYLIST_EXTENDED_WAIT_SECONDS)
        start = time.time()
        last_bytes = 0
        last_progress = start
        while True:
            elapsed = time.time() - start
            with self._state_lock:
                pumped = self._bytes_pumped
            if pumped > last_bytes:
                last_bytes = pumped
                last_progress = time.time()

            if os.path.exists(self.playlist_path) and os.path.getsize(self.playlist_path) > 100:
                try:
                    with open(self.playlist_path, "r", encoding="utf-8") as f:
                        ready, _stats = hls_playlist_is_ready(
                            f.readlines(),
                            segment_dir=self.temp_dir,
                            require_stable_start=is_fresh_transcode_profile(self.profile),
                        )
                    if ready:
                        return True
                except OSError:
                    LOG.debug("HLSConverter.wait_for_playlist: ignored exception", exc_info=True)
            if not self.is_alive():
                with self._state_lock:
                    if not self._startup_error:
                        self._startup_error = "FFmpeg exited before producing an HLS playlist"
                return False

            if elapsed >= timeout:
                stalled = (time.time() - last_progress) > 3.0
                if elapsed >= extended_timeout or stalled or last_bytes == 0:
                    return False
            time.sleep(0.2)

    def can_serve_bootstrap(self):
        return self.is_alive() and self.has_upstream_data()


class StreamBuffer:
    def __init__(self, max_size=16 * 1024 * 1024, initial_fill=128 * 1024):
        self.max_size = max_size
        self.initial_fill = initial_fill
        self.buffer = collections.deque()
        self.current_size = 0
        self.lock = threading.Lock()
        self.not_empty = threading.Condition(self.lock)
        self.not_full = threading.Condition(self.lock)
        self.closed = False
        self.error = None
        self.has_filled = False

    def write(self, chunk):
        with self.lock:
            if self.closed:
                return
            while self.current_size + len(chunk) > self.max_size:
                if self.closed: return
                self.not_full.wait()
            self.buffer.append(chunk)
            self.current_size += len(chunk)
            
            if not self.has_filled:
                if self.current_size >= self.initial_fill:
                    self.has_filled = True
                    self.not_empty.notify_all()
            else:
                self.not_empty.notify()

    def read(self):
        with self.lock:
            while not self.buffer or (not self.has_filled and not self.closed):
                if self.closed:
                    if self.buffer: break
                    if self.error: raise self.error
                    return None
                
                # Check fill again in case it changed while we waited
                if not self.has_filled and self.current_size >= self.initial_fill:
                    self.has_filled = True
                    break
                    
                self.not_empty.wait()
            
            chunk = self.buffer.popleft()
            self.current_size -= len(chunk)
            self.not_full.notify()
            return chunk

    def close(self, error=None):
        with self.lock:
            self.closed = True
            self.error = error
            self.not_empty.notify_all()
            self.not_full.notify_all()

    def is_closed(self):
        with self.lock:
            return self.closed


_ALLOWED_UPSTREAM_SCHEMES = ("http", "https")
_REDIRECT_SAFE_HEADERS = frozenset(("accept", "range", "if-range", "user-agent"))


def _url_origin(url):
    """Return the scheme, host and effective port used for redirect checks."""
    try:
        parts = urllib.parse.urlsplit(str(url or ""))
        scheme = parts.scheme.lower()
        host = (parts.hostname or "").lower().rstrip(".")
        port = parts.port
    except (TypeError, ValueError):
        return None
    if scheme not in _ALLOWED_UPSTREAM_SCHEMES or not host:
        return None
    return scheme, host, port if port is not None else (443 if scheme == "https" else 80)


class _CrossOriginRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Keep channel headers off a host the channel did not name explicitly."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        current_origin = _url_origin(req.full_url)
        target_origin = _url_origin(newurl)
        if redirected is None or (current_origin is not None and current_origin == target_origin):
            return redirected
        for collection in (redirected.headers, redirected.unredirected_hdrs):
            for name in list(collection):
                if name.lower() not in _REDIRECT_SAFE_HEADERS:
                    del collection[name]
        return redirected


def _open_upstream(req, timeout):
    """Open an upstream URL with credential-safe redirect handling."""
    return urllib.request.build_opener(_CrossOriginRedirectHandler()).open(req, timeout=timeout)


def is_allowed_upstream_url(url) -> bool:
    """Only fetch http(s) upstreams on behalf of a request.

    The proxy listens on the LAN while casting. urllib also opens ``file://``
    and ``ftp://`` URLs, so an unchecked ``url=`` parameter let any device on
    the network read local files (the config with provider passwords) or use
    the app as an open relay.
    """
    try:
        scheme = urllib.parse.urlsplit(str(url or "")).scheme.lower()
    except ValueError:
        return False
    return scheme in _ALLOWED_UPSTREAM_SCHEMES


_URI_ATTR_RX = re.compile(r'URI="([^"]*)"')


def rewrite_playlist_for_gateway(text: str, base_url: str, to_gateway) -> str:
    """Point every URI in an HLS playlist at the header gateway.

    ``base_url`` is where the playlist really came from (after redirects), so
    relative URIs are resolved against the upstream, not the gateway path.
    """
    def convert(uri: str) -> str:
        uri = uri.strip()
        if not uri:
            return uri
        absolute = urllib.parse.urljoin(base_url, uri)
        return to_gateway(absolute) if is_allowed_upstream_url(absolute) else uri

    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            out.append(line)
        elif stripped.startswith('#'):
            out.append(_URI_ATTR_RX.sub(lambda m: 'URI="%s"' % convert(m.group(1)), line))
        else:
            out.append(convert(stripped))
    return "\n".join(out) + "\n"


def _is_safe_segment_name(name: str) -> bool:
    """Reject path traversal / separators in a transcode segment filename."""
    if not name or name in (".", ".."):
        return False
    if ".." in name or "/" in name or "\\" in name or "\x00" in name:
        return False
    # A drive-relative name ("C:file") escapes the folder it is joined to:
    # Windows resolves it against that drive's current directory.
    if ":" in name:
        return False
    return True


class StreamProxyHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # BaseHTTPRequestHandler.log_message writes to sys.stderr, which is None
        # in PyInstaller --noconsole / windowed builds. Touching it raises
        # AttributeError on the FIRST line of every response (send_response →
        # log_request → log_message), the handler dies, and the receiver sees an
        # empty reply. Route through our own LOG instead so the bundled exe can
        # actually serve responses.
        try:
            LOG.debug("proxy %s - %s", self.address_string(), format % args)
        except Exception:
            LOG.debug("StreamProxyHandler.log_message: ignored exception", exc_info=True)

    def log_error(self, format, *args):
        try:
            LOG.info("proxy %s - %s", self.address_string(), format % args)
        except Exception:
            LOG.debug("StreamProxyHandler.log_error: ignored exception", exc_info=True)

    def _send_no_cache_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.end_headers()

    def _strip_access_token(self, parsed):
        """The request path without its secret prefix, or None when it is wrong.

        Every URL the proxy hands out starts with ``/<token>/``. A device on
        the LAN that did not get a URL from us cannot guess it, so it cannot
        use the proxy at all.
        """
        token = get_proxy().token
        prefix = "/" + token + "/"
        if not token or not parsed.path.startswith(prefix):
            return None
        return parsed._replace(path=parsed.path[len(prefix) - 1:])

    def do_HEAD(self):
        parsed = self._strip_access_token(urllib.parse.urlparse(self.path))
        if parsed is None or not parsed.path.startswith('/g/'):
            return self.send_error(404)
        return self._serve_gateway(parsed, head=True)

    # ------------------------------------------------------------------ #
    # /g/<sid>/<scheme>/<host>/<path>: the channel's own URL, fetched with
    # the channel's HTTP headers.
    #
    # Casting hands a URL to code that fetches it without our headers:
    # Caster's engine (probe, relay, RAOP pipe) and the receivers
    # themselves. A channel that needs a User-Agent or Referer is refused
    # by its provider on every one of those requests. The gateway adds
    # them. The upstream path is kept in the gateway path, so a playlist's
    # relative segment URLs resolve back through the gateway on their own;
    # absolute ones are rewritten to it.
    # ------------------------------------------------------------------ #
    _GATEWAY_PLAYLIST_LIMIT = 4 * 1024 * 1024
    _GATEWAY_PASS_HEADERS = ('Range', 'Accept', 'If-Range')
    _GATEWAY_RETURN_HEADERS = ('Content-Type', 'Content-Length', 'Content-Range',
                               'Accept-Ranges', 'Last-Modified', 'ETag')

    def _serve_gateway(self, parsed, head=False):
        parts = parsed.path.split('/', 5)
        if len(parts) < 5:
            return self.send_error(404)
        sid, scheme, netloc = parts[2], parts[3], parts[4]
        rest = parts[5] if len(parts) > 5 else ''
        upstream = f"{scheme}://{netloc}/{rest}" + (f"?{parsed.query}" if parsed.query else "")
        if not is_allowed_upstream_url(upstream):
            return self.send_error(403)
        proxy = get_proxy()
        # The gateway URL carries the upstream host, and the token in it is
        # handed to every receiver on the LAN. Sending the channel's
        # credentials to whatever host the request names would leak them, so
        # they only go to the host this session was created for (plus any
        # host the provider redirected it to).
        request_headers = proxy.gateway_headers_for(sid, netloc)
        if request_headers is None:
            return self.send_error(404)
        if not request_headers:
            LOG.info("Gateway request names a host this session does not use: %s", netloc)
            # A redirected playlist's segments live on such a host. The channel's
            # User-Agent follows them as it followed the redirect.
            agent = (proxy.gateway_headers(sid) or {}).get('User-Agent')
            if agent:
                request_headers['User-Agent'] = agent
        if not any(k.lower() == 'user-agent' for k in request_headers):
            request_headers['User-Agent'] = self.headers.get('User-Agent') or _DEFAULT_UPSTREAM_USER_AGENT
        for name in self._GATEWAY_PASS_HEADERS:
            value = self.headers.get(name)
            if value:
                request_headers[name] = value
        req = urllib.request.Request(upstream, headers=request_headers,
                                     method='HEAD' if head else 'GET')
        try:
            resp = _open_upstream(req, timeout=20)
        except urllib.error.HTTPError as err:
            try:
                self.send_response(err.code)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Content-Length', '0')
                self.end_headers()
            finally:
                err.close()
            return
        except Exception as err:
            LOG.info("Gateway could not reach upstream: %s", type(err).__name__)
            return self.send_error(502)
        with resp:
            ctype = (resp.headers.get('Content-Type') or '').lower()
            final = urllib.parse.urlsplit(resp.geturl())
            path_lower = final.path.lower()
            playlist = 'mpegurl' in ctype or path_lower.endswith(('.m3u8', '.m3u'))
            if playlist and not head:
                try:
                    body = resp.read(self._GATEWAY_PLAYLIST_LIMIT + 1)
                except OSError as err:
                    # The provider stalled or reset while the playlist was
                    # being read. The handler used to die here, and the
                    # receiver saw an empty reply instead of an answer.
                    LOG.info("Gateway could not read the playlist: %s", type(err).__name__)
                    return self.send_error(502)
                if len(body) <= self._GATEWAY_PLAYLIST_LIMIT:
                    try:
                        text = body.decode('utf-8-sig', errors='replace')
                        data = rewrite_playlist_for_gateway(
                            text, resp.geturl(), lambda url: proxy.gateway_url(url, sid)).encode('utf-8')
                        self.send_response(resp.status)
                        self.send_header('Content-Type', resp.headers.get('Content-Type')
                                         or 'application/vnd.apple.mpegurl')
                        self.send_header('Content-Length', str(len(data)))
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self._send_no_cache_headers()
                        self.end_headers()
                        self.wfile.write(data)
                    except OSError as err:
                        # The receiver went away in the middle of the answer.
                        LOG.info("Gateway could not send the playlist: %s", type(err).__name__)
                    return
                prefix = body
            else:
                prefix = b''
            self.send_response(resp.status)
            for name in self._GATEWAY_RETURN_HEADERS:
                value = resp.headers.get(name)
                if value and not (prefix and name == 'Content-Length'):
                    self.send_header(name, value)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            if head:
                return
            try:
                if prefix:
                    self.wfile.write(prefix)
                while True:
                    chunk = resp.read(64 * 1024)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            except OSError:
                # The receiver or the engine hung up; the upstream closes with resp.
                LOG.debug("Gateway client disconnected", exc_info=True)

    def do_GET(self):
        parsed = self._strip_access_token(urllib.parse.urlparse(self.path))
        if parsed is None:
            return self.send_error(404)
        if parsed.path.startswith('/g/'):
            return self._serve_gateway(parsed)

        # 1. --- Route: /audio or /stream (High-Speed Buffered Proxy) ---
        if parsed.path in ('/audio', '/stream', '/proxy'):
            query = urllib.parse.parse_qs(parsed.query)
            target_url = query.get('url', [None])[0]
            if not target_url: return self.send_error(400)
            if not is_allowed_upstream_url(target_url):
                LOG.info("Proxy refused a non-HTTP upstream URL")
                return self.send_error(403)
            mode = (query.get('mode', [None])[0] or '').strip().lower()
            
            headers_json = query.get('headers', [None])[0]
            req_headers = {}
            if headers_json:
                try: req_headers = json.loads(base64.b64decode(headers_json).decode())
                except:
                    LOG.debug("StreamProxyHandler.do_GET: ignored exception", exc_info=True)
            req_headers = normalize_request_headers(req_headers)
            
            # --- RADIO Path ---
            target_lower = target_url.lower()
            force_audio = mode == "audio"
            if force_audio or "radio" in target_lower or "streamon.fm" in target_lower or parsed.path == '/audio':
                self.send_response(200)
                self.send_header('Content-Type', 'audio/mpeg')
                self.send_header('Icy-MetaData', '1')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()

                # Determine if we need transcoding — only skip for plain MP3 streams
                is_mp3 = target_lower.endswith(".mp3")
                needs_transcode = not is_mp3

                # Shared buffer for decoupling download from client write
                # 128KB fill ≈ 3s at 320kbps output, absorbs FFmpeg startup latency
                stream_buffer = StreamBuffer(max_size=16 * 1024 * 1024, initial_fill=128 * 1024)

                def _upstream_worker():
                    proc = None
                    try:
                        if needs_transcode:
                            cmd = [
                                get_ffmpeg_path(), "-hide_banner", "-loglevel", "error",
                                "-probesize", "32k", "-analyzeduration", "500000",
                                "-i", "pipe:0", "-vn",
                                "-c:a", "libmp3lame", "-b:a", "320k", "-ar", "44100",
                                "-f", "mp3", "pipe:1"
                            ]
                            creation_flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
                            proc = subprocess.Popen(
                                cmd,
                                stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL,
                                creationflags=creation_flags
                            )
                            
                            # Feed ffmpeg in a sub-thread so we can read stdout in this thread
                            def _feeder():
                                try:
                                    req = urllib.request.Request(target_url, headers=req_headers)
                                    with _open_upstream(req, timeout=15) as resp:
                                        while proc and proc.poll() is None and not stream_buffer.is_closed():
                                            # Use smaller chunks (8KB) for smoother flow
                                            chunk = resp.read(8192)
                                            if not chunk: break
                                            try:
                                                proc.stdin.write(chunk)
                                                proc.stdin.flush()
                                            except: break
                                except Exception:
                                    LOG.debug("StreamProxyHandler.do_GET._upstream_worker._feeder: ignored exception", exc_info=True)
                                finally:
                                    if proc and proc.stdin:
                                        try: proc.stdin.close()
                                        except:
                                            LOG.debug("StreamProxyHandler.do_GET._upstream_worker._feeder: ignored exception", exc_info=True)

                            threading.Thread(target=_feeder, daemon=True).start()

                            # Read ffmpeg stdout -> buffer
                            while not stream_buffer.is_closed():
                                chunk = proc.stdout.read(8192)
                                if not chunk: break
                                stream_buffer.write(chunk)
                            
                            if proc.poll() is None:
                                proc.terminate()
                            try:
                                proc.wait(timeout=3)
                            except subprocess.TimeoutExpired:
                                proc.kill()
                                proc.wait()
                        else:
                            # Direct download -> buffer
                            req = urllib.request.Request(target_url, headers=req_headers)
                            with _open_upstream(req, timeout=15) as resp:
                                while not stream_buffer.is_closed():
                                    chunk = resp.read(8192)
                                    if not chunk: break
                                    stream_buffer.write(chunk)
                        
                        stream_buffer.close()
                    except Exception as e:
                        if stream_buffer.is_closed():
                            stream_buffer.close()
                        else:
                            LOG.info("Audio upstream worker ended: %s", e)
                            stream_buffer.close(error=e)
                    finally:
                        if proc and proc.poll() is None:
                            try:
                                proc.terminate()
                                proc.wait(timeout=3)
                            except Exception:
                                try:
                                    proc.kill()
                                except Exception:
                                    LOG.debug("StreamProxyHandler.do_GET._upstream_worker: ignored exception", exc_info=True)

                # Start the producer thread
                threading.Thread(target=_upstream_worker, daemon=True).start()

                # Consumer: Serve to client
                try:
                    while True:
                        chunk = stream_buffer.read()
                        if chunk is None: break
                        self.wfile.write(chunk)
                except Exception:
                    # Client disconnected
                    stream_buffer.close() # Signal stop to producer if blocked
                    pass
                return

            # --- VIDEO Path (HLS Redirect) ---
            hls_url = get_proxy().get_transcoded_url(target_url, headers=req_headers, transcode_profile="auto")
            self.send_response(302)
            self.send_header('Location', hls_url)
            self.end_headers()
            return

        # 3. --- Route: /transcode/<session_id>/... ---
        if parsed.path.startswith('/transcode/'):
            parts = parsed.path.split('/')
            if len(parts) >= 4:
                session_id, filename = parts[2], parts[3]
                if not _is_safe_segment_name(filename):
                    return self.send_error(404)
                converter = get_proxy().get_converter(session_id)
                if not converter: return self.send_error(404)
                converter.touch()

                if filename == "stream.m3u8":
                    # Serve real FFmpeg output when available. Only use bootstrap after
                    # upstream media starts flowing; otherwise Chromecast can appear to
                    # play a dead stream and never request real segments.
                    # Cap playlist hold time below Chromecast's internal manifest-fetch
                    # timeout (~8-10s). If FFmpeg isn't ready in that window but upstream
                    # bytes are arriving, serve the 1s bootstrap segment so the receiver
                    # gets a valid playlist immediately and re-polls — beats 503 →
                    # MEDIA_LOAD_FAILED, even for fresh-session profiles.
                    if not converter.wait_for_playlist(
                        timeout=_REAL_HLS_PLAYLIST_WAIT_SECONDS,
                        extended_timeout=_REAL_HLS_PLAYLIST_WAIT_SECONDS + _HLS_PLAYLIST_EXTENDED_WAIT_SECONDS,
                    ):
                        if not converter.can_serve_bootstrap():
                            detail = converter.startup_error() or "HLS converter is waiting for upstream media"
                            LOG.info("HLS playlist unavailable for session %s: %s", session_id, detail)
                            data = detail.encode("utf-8", errors="replace")
                            self.send_response(503)
                            self.send_header('Content-Type', 'text/plain; charset=utf-8')
                            self.send_header('Access-Control-Allow-Origin', '*')
                            self._send_no_cache_headers()
                            self.send_header('Content-Length', str(len(data)))
                            self.end_headers()
                            self.wfile.write(data)
                            return

                        LOG.info("Serving bootstrap playlist for session %s while FFmpeg warms up", session_id)
                        data = (
                            "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:2\n"
                            "#EXT-X-MEDIA-SEQUENCE:0\n#EXT-X-DISCONTINUITY\n"
                            "#EXTINF:1.0,\n"
                            f"{get_proxy().base_url()}/bootstrap.ts\n"
                        ).encode('utf-8')
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/vnd.apple.mpegurl')
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self._send_no_cache_headers()
                        self.send_header('Content-Length', str(len(data)))
                        self.end_headers()
                        self.wfile.write(data)
                        return

                    # Real playlist rewrite
                    try:
                        with open(converter.playlist_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                        drop_unstable_start = is_fresh_transcode_profile(converter.profile)
                        effective_lines = (
                            filter_unstable_hls_start(lines, converter.temp_dir)
                            if drop_unstable_start else lines
                        )
                        stats = hls_playlist_stats(effective_lines)
                        base = f"{get_proxy().base_url()}/transcode/{session_id}/"
                        data = rewrite_hls_playlist(effective_lines, base).encode("utf-8")
                        LOG.debug(
                            "Serving HLS playlist for session %s: media_sequence=%s segments=%s duration=%.2fs first=%s",
                            session_id,
                            stats["media_sequence"],
                            stats["segment_count"],
                            stats["duration"],
                            stats["first_segment"],
                        )
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/vnd.apple.mpegurl')
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self._send_no_cache_headers()
                        self.send_header('Content-Length', str(len(data)))
                        self.end_headers()
                        self.wfile.write(data)
                    except: self.send_error(500)
                    return
                
                # Serve segments
                file_path = os.path.join(converter.temp_dir, filename)
                if not os.path.exists(file_path): return self.send_error(404)
                try:
                    file_size = os.path.getsize(file_path)
                except OSError:
                    return self.send_error(404)
                self.send_response(200)
                self.send_header('Content-Type', 'video/mp2t')
                self.send_header('Access-Control-Allow-Origin', '*')
                self._send_no_cache_headers()
                self.send_header('Content-Length', str(file_size))
                self.end_headers()
                try:
                    with open(file_path, 'rb') as f: shutil.copyfileobj(f, self.wfile)
                except:
                    LOG.debug("StreamProxyHandler.do_GET: ignored exception", exc_info=True)
                return

        # 4. --- Route: /bootstrap.ts (1s black segment) ---
        if parsed.path == '/bootstrap.ts':
            self.send_response(200)
            self.send_header('Content-Type', 'video/mp2t')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            cmd = [
                get_ffmpeg_path(), "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "color=c=black:s=640x360:r=10:d=1",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-t", "1", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-b:v", "1M",
                "-c:a", "aac", "-b:a", "64k", "-f", "mpegts", "-muxrate", "2M", "pipe:1"
            ]
            creation_flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=creation_flags)
            try:
                data = proc.stdout.read()
                if data: self.wfile.write(data)
            except:
                LOG.debug("StreamProxyHandler.do_GET: ignored exception", exc_info=True)
            finally:
                try: proc.terminate()
                except:
                    LOG.debug("StreamProxyHandler.do_GET: ignored exception", exc_info=True)
            return

        self.send_error(404)


class StreamProxy:
    def __init__(self):
        self._lifecycle = threading.RLock()
        self.server = None
        self.thread = None
        self.port = 0
        self.host = self._get_local_ip()
        # Secret first path segment of every URL we hand out; see
        # StreamProxyHandler._strip_access_token.
        self.token = secrets.token_urlsafe(16)
        # Header gateway sessions: sid -> the channel's request headers.
        self._gateway_sessions = {}
        self.converters = {}
        self.converter_sources = {}
        # Reentrant: the cleanup loop holds this lock and calls
        # _expire_gateway_sessions, which takes it again on the same thread.
        # A plain Lock deadlocked there and wedged every other user of it.
        self.lock = threading.RLock()
        self._cleanup_thread = None
        self._running = False
        # Wakes the cleanup loop at once on stop(). Its old flat sleep(10) meant
        # stop() always waited out the 2 s join below, in the app and in tests.
        self._stop_event = threading.Event()
        self._firewall_rule_name = None

    @staticmethod
    def _address_available(address):
        if not address:
            return False
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
                probe.bind((address, 0))
            return True
        except OSError:
            return False

    def _get_local_ip(self, exclude=None):
        """Choose an assigned IPv4 address. A hostname may still list an old adapter."""
        def usable(ip):
            return ip and ip != exclude and not ip.startswith('127.') and self._address_available(ip)

        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:
                route.connect(('8.8.8.8', 80))
                address = route.getsockname()[0]
            if usable(address):
                return address
        except OSError:
            LOG.debug("No routed address available for casting", exc_info=True)
        try:
            for entry in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
                address = entry[4][0]
                if usable(address):
                    return address
        except OSError:
            LOG.debug("Could not resolve a local adapter address for casting", exc_info=True)
        return '127.0.0.1'

    def start(self):
        with self._lifecycle:
            self._start_server()

    def _start_server(self):
        if self.server:
            if self._address_available(self.host):
                return
            self.stop()
        try:
            self.server = socketserver.ThreadingTCPServer((self.host, 0), StreamProxyHandler)
        except OSError as error:
            if error.errno != errno.EADDRNOTAVAIL and getattr(error, "winerror", None) != 10049:
                raise
            replacement = self._get_local_ip(exclude=self.host)
            if replacement.startswith("127.") and not self.host.startswith("127."):
                raise OSError(_("No local network address is available for casting. Reconnect and try again.")) from error
            try:
                self.server = socketserver.ThreadingTCPServer((replacement, 0), StreamProxyHandler)
            except OSError as retry:
                if retry.errno != errno.EADDRNOTAVAIL and getattr(retry, 'winerror', None) != 10049:
                    raise
                raise OSError(_("No local network address is available for casting. Reconnect and try again.")) from retry
            self.host = replacement
        # The handler threads stream for as long as the receiver listens. As
        # ordinary threads they would be joined when the server closes and
        # when the interpreter exits, so the app would not go away while a
        # cast was playing.
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        self._running = True
        self._stop_event.clear()
        self._ensure_firewall_rule()
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       kwargs={"poll_interval": 0.1}, daemon=True)
        self.thread.start()
        self._cleanup_thread = threading.Thread(target=self._cleanup_loop, daemon=True)
        self._cleanup_thread.start()
        LOG.info(f"Proxy started at http://{self.host}:{self.port}")

    def stop(self):
        with self._lifecycle:
            self._stop_server()

    def _stop_server(self):
        self._running = False
        self._stop_event.set()
        server = self.server
        if server:
            self.server = None
            try:
                server.shutdown()
            except Exception:
                LOG.debug("StreamProxy.stop: ignored exception", exc_info=True)
            try:
                server.server_close()
            except Exception:
                LOG.debug("StreamProxy.stop: ignored exception", exc_info=True)
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
        self.thread = None
        with self.lock:
            converters = list(self.converters.values())
            self.converters.clear()
            self.converter_sources.clear()
        for c in converters:
            try:
                c.stop()
            except Exception:
                LOG.debug("StreamProxy.stop: ignored exception", exc_info=True)
        if self._cleanup_thread and self._cleanup_thread.is_alive():
            self._cleanup_thread.join(timeout=2.0)
        self._cleanup_thread = None
        self._remove_firewall_rule()

    def base_url(self):
        return f"http://{self.host}:{self.port}/{self.token}"

    def gateway_url(self, target_url, sid):
        """``target_url`` as served through the header gateway session ``sid``."""
        parts = urllib.parse.urlsplit(target_url)
        path = parts.path or "/"
        url = f"{self.base_url()}/g/{sid}/{parts.scheme.lower()}/{parts.netloc}{path}"
        return url + (f"?{parts.query}" if parts.query else "")

    def get_gateway_url(self, target_url, headers):
        """A LAN URL that fetches ``target_url`` with ``headers`` attached.

        Sessions are keyed by the header set, so every URL of one channel -
        playlist, segments, redirects - shares one session. The session also
        remembers the host it was created for: the channel's credentials must
        not follow a request that names some other host.
        """
        clean = normalize_request_headers(headers, add_default_user_agent=False)
        sid = hashlib.sha256(json.dumps(clean, sort_keys=True).encode()).hexdigest()[:20]
        host = urllib.parse.urlsplit(str(target_url or "")).netloc.lower()
        with self.lock:
            entry = self._gateway_sessions.get(sid)
            # The hosts accumulate: one header set serves every URL the app
            # issues with it (a provider's channels share one cookie), and a
            # redirect the provider taught the proxy about has to survive the
            # next URL. Replacing the set lost those hosts, and the channel's
            # credentials stopped going to them.
            hosts = set(entry["hosts"]) if entry else set()
            if host:
                hosts.add(host)
            self._gateway_sessions[sid] = {"headers": clean,
                                           "hosts": hosts,
                                           "used": time.time()}
        return self.gateway_url(target_url, sid)

    def gateway_headers(self, sid):
        with self.lock:
            entry = self._gateway_sessions.get(sid)
        return dict(entry["headers"]) if entry is not None else None

    def gateway_headers_for(self, sid, host):
        """The channel's headers, if this session may send them to ``host``.

        The gateway URL carries the upstream host, and the token in it is
        handed to every receiver on the LAN, so the channel's credentials
        only go to the host the session was created for (plus any host the
        provider redirected it to). ``None`` means the session is unknown; an
        empty dict means the host is not one of its own.
        """
        with self.lock:
            entry = self._gateway_sessions.get(sid)
            if entry is None:
                return None
            entry["used"] = time.time()
        if str(host or "").lower() not in entry["hosts"]:
            return {}
        return dict(entry["headers"])

    def gateway_hosts(self, sid):
        """The hosts this session may send the channel's headers to."""
        with self.lock:
            entry = self._gateway_sessions.get(sid)
        return frozenset(entry["hosts"]) if entry is not None else frozenset()

    def note_gateway_host(self, sid, host):
        """Remember a host the provider redirected this session to."""
        host = str(host or "").lower()
        if not host:
            return
        with self.lock:
            entry = self._gateway_sessions.get(sid)
            if entry is not None:
                entry["hosts"].add(host)

    def get_stream_url(self, target_url, headers=None, mode="auto"):
        params = {'url': target_url, 'mode': mode}
        if headers:
            if isinstance(headers, dict):
                clean = normalize_request_headers(headers, add_default_user_agent=False)
                params['headers'] = base64.b64encode(json.dumps(clean).encode()).decode()
            else: params['headers'] = headers
        return f"{self.base_url()}/stream?{urllib.parse.urlencode(params)}"

    def get_audio_url(self, target_url, headers=None):
        return self.get_stream_url(target_url, headers, mode="audio")

    def get_transcoded_url(self, target_url, headers=None, transcode_profile="auto"):
        tag = transcode_profile
        source_key = hashlib.md5(f"{target_url}|{tag}".encode()).hexdigest()
        fresh_session = is_fresh_transcode_profile(tag)
        if fresh_session:
            session_id = secrets.token_hex(16)
        else:
            session_id = source_key

        # Stopping a converter waits up to 7 s for ffmpeg, so it happens after
        # the lock is released: every request handler needs this lock to find
        # its converter, and holding it here froze all cast playback meanwhile.
        retired = []
        with self.lock:
            if fresh_session:
                old_sessions = list(self.converter_sources.values())
                self.converter_sources.clear()
                for old_session in old_sessions:
                    old_converter = self.converters.pop(old_session, None)
                    if old_converter:
                        retired.append(old_converter)
                self.converters[session_id] = HLSConverter(target_url, headers, transcode_profile)
                self.converter_sources[source_key] = session_id
            elif session_id not in self.converters:
                self.converters[session_id] = HLSConverter(target_url, headers, transcode_profile)
            else:
                existing = self.converters[session_id]
                if existing.headers != normalize_request_headers(headers):
                    # The channel's credentials changed - a provider that
                    # rotates its session cookie. The running ffmpeg still
                    # has the old ones and the provider refuses it, so the
                    # cast died until the converter was retired.
                    retired.append(existing)
                    self.converters[session_id] = HLSConverter(
                        target_url, headers, transcode_profile)
                else:
                    existing.touch()
        for old_converter in retired:
            try:
                old_converter.stop()
            except Exception:
                LOG.debug("StreamProxy.get_transcoded_url: ignored exception", exc_info=True)
        return f"{self.base_url()}/transcode/{session_id}/stream.m3u8"

    def get_converter(self, session_id):
        with self.lock: return self.converters.get(session_id)

    def _cleanup_loop(self):
        while self._running:
            # wait(10) instead of sleep(10): stop() sets the event and this thread
            # exits at once, so its join below returns instead of timing out.
            if self._stop_event.wait(10):
                return
            now = time.time()
            stale_converters = []
            with self.lock:
                stale = [sid for sid, c in self.converters.items() if now - c.last_access > 60]
                if stale:
                    for sid in stale:
                        stale_converters.append(self.converters.pop(sid))
                    dead_set = set(stale)
                    self.converter_sources = {
                        key: sid
                        for key, sid in self.converter_sources.items()
                        if sid not in dead_set
                    }
                self._expire_gateway_sessions(now)
            for c in stale_converters:
                try:
                    c.stop()
                except Exception:
                    LOG.debug("StreamProxy._cleanup_loop: ignored exception", exc_info=True)

    def _expire_gateway_sessions(self, now: float) -> None:
        """Drop the gateway sessions nothing uses any more.

        A session holds the channel's own request headers, so an unused one
        must not live for the rest of the session.
        """
        with self.lock:
            for sid in [sid for sid, entry in self._gateway_sessions.items()
                        if now - float(entry.get("used") or 0) > _GATEWAY_SESSION_TTL_S]:
                self._gateway_sessions.pop(sid, None)

    def _ensure_firewall_rule(self):
        if os.name != "nt" or not self.port: return
        rule_name = f"IPTV Proxy ({self.port})"
        self._firewall_rule_name = rule_name
        try:
            flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            subprocess.run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={rule_name}"], capture_output=True, creationflags=flags)
            subprocess.run(["netsh", "advfirewall", "firewall", "add", "rule", f"name={rule_name}", "dir=in", "action=allow", "protocol=TCP", f"localport={self.port}", "profile=private,domain"], capture_output=True, creationflags=flags)
        except:
            LOG.debug("StreamProxy._ensure_firewall_rule: ignored exception", exc_info=True)

    def _remove_firewall_rule(self):
        if os.name != "nt" or not self._firewall_rule_name: return
        try:
            flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            subprocess.run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={self._firewall_rule_name}"], capture_output=True, creationflags=flags)
        except:
            LOG.debug("StreamProxy._remove_firewall_rule: ignored exception", exc_info=True)
        self._firewall_rule_name = None

_PROXY = None
_PROXY_LOCK = threading.Lock()


def get_proxy():
    global _PROXY
    if _PROXY is None:
        with _PROXY_LOCK:
            if _PROXY is None:
                _PROXY = StreamProxy()
    return _PROXY


def stop_proxy() -> None:
    """Stop the global proxy and the FFmpeg it started, if there is one.

    The proxy's converters are child processes: when the app quits without
    stopping them they outlive it, keep the provider's stream slot and keep
    writing segments into their temp folder. The firewall rule the proxy
    added goes with them.
    """
    global _PROXY
    with _PROXY_LOCK:
        proxy, _PROXY = _PROXY, None
    if proxy is None:
        return
    try:
        proxy.stop()
    except Exception:
        LOG.debug("stop_proxy: ignored exception", exc_info=True)
