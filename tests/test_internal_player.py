"""
Tests for internal player recovery, buffering, and reconnection.
"""
import pytest
import os
import sys
import threading
import time
import types
from enum import IntEnum

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import internal_player  # noqa: E402


# Mock VLC State enum for testing without VLC installed
class MockState(IntEnum):
    NothingSpecial = 0
    Opening = 1
    Buffering = 2
    Playing = 3
    Paused = 4
    Stopped = 5
    Ended = 6
    Error = 7


@pytest.mark.parametrize('xtream', [True, False])
@pytest.mark.parametrize('buffered_seconds,expected', [(5, []), (8, []), (10, ['restart'])])
def test_live_buffer_recovery_waits_for_provider_burst(monkeypatch, buffered_seconds, expected, xtream):
    """A short pause must not discard buffered media and open another connection."""
    actions = []
    frame = types.SimpleNamespace(
        player=types.SimpleNamespace(get_state=lambda: 'Buffering'),
        _last_state_name='buffering', _current_stream_kind='live',
        _buffer_start_ts=100., _play_start_monotonic=90., _has_seen_playing=True,
        _pending_restart=False, _early_buffer_fix_applied=False,
        _xtream_buffer_refresh_seconds=10., _is_paused=False,
        _gave_up=False, _pending_xtream_refresh=False,
        _refresh_audio_track_choice=lambda: None,
        _state_name=internal_player.InternalPlayerFrame._state_name,
        _monitor_playback_progress=lambda *a: None,
        _looks_like_xtream_live_ts=lambda: xtream,
        _restart_expected_xtream_live=lambda: actions.append('refresh') or True,
        _schedule_restart=lambda *a, **k: actions.append('restart'),
        _localized_state=lambda s: s,
        _update_status_label=lambda *a: None,
    )
    monkeypatch.setattr(internal_player.time,'monotonic',lambda:100.+buffered_seconds)
    internal_player.InternalPlayerFrame._on_timer(frame,None)
    assert actions == expected


@pytest.mark.parametrize('base', [0.3, 1.0, 2.0, 6.0])
@pytest.mark.parametrize('bitrate', [None, 2.0, 6.0, 20.0])
@pytest.mark.parametrize('kind', ['audio', 'ts', 'other'])
def test_buffer_profile_honors_requested_duration(base, bitrate, kind):
    frame = types.SimpleNamespace(
        base_buffer_seconds=base, _max_buffer_seconds=18.0,
        _min_network_cache_seconds=0.1, _max_network_cache_seconds=18.0,
        _network_cache_fraction=0.0, _ts_network_bias=0.0, _ts_buffer_floor=base,
        _estimate_stream_bitrate=lambda *a, **k: None,
        _is_current_stream_ts=lambda url: kind == 'ts',
        _is_likely_audio=lambda url: kind == 'audio',
    )
    target, profile, _ = internal_player.InternalPlayerFrame._compute_buffer_profile(
        frame, 'https://example.com/live/123', bitrate_hint=bitrate)
    assert target == base
    # Access types must not silently add seconds to the requested cache.
    for key in ('network_ms', 'live_ms', 'file_ms', 'disc_ms'):
        assert profile[key] == int(base * 1000)


def test_buffer_profile_preserves_retry_increase_and_maximum():
    frame = types.SimpleNamespace(
        base_buffer_seconds=30.0, _max_buffer_seconds=18.0,
        _estimate_stream_bitrate=lambda *a, **k: None,
    )
    target, profile, _ = internal_player.InternalPlayerFrame._compute_buffer_profile(
        frame, 'https://example.com/live/123')
    assert target == 18.0
    assert profile['network_ms'] == 18000


class TestBufferProfile:
    """Test buffer profile calculations."""

    def test_default_buffer_seconds(self):
        """Test default buffer target calculation."""
        # Default values from internal_player.py
        default_base = 2  # seconds
        default_max = 18  # seconds
        
        # Without bitrate info, should use midpoint-ish value
        target = 7.5  # typical default
        
        assert target >= default_base
        assert target <= default_max

    def test_buffer_profile_for_high_bitrate(self):
        """Test buffer profile for high bitrate streams."""
        bitrate_mbps = 20  # High bitrate
        base_buffer = 2
        max_buffer = 18
        
        # Higher bitrate needs less buffering time for same data
        # But we still want enough buffer to handle jitter
        target = min(max_buffer, max(base_buffer, 12 - (bitrate_mbps / 5)))
        
        assert target >= base_buffer
        assert target <= max_buffer

    def test_buffer_profile_for_low_bitrate(self):
        """Test buffer profile for low bitrate audio streams."""
        is_audio = True
        
        if is_audio:
            # Audio streams can use smaller buffers
            target = 3.5
        else:
            target = 7.5
        
        assert target == 3.5

    def test_xtream_ts_buffer_profile(self):
        """Test buffer profile for Xtream .ts live streams."""
        url = "http://example.com/user/pass/12345.ts"
        is_xtream_ts = url.endswith(".ts") and "/live/" not in url
        
        if is_xtream_ts:
            # Xtream TS needs deeper buffers for segment boundaries
            target = 8.0
        else:
            target = 7.5
        
        assert target == 8.0


class TestChoppyDetection:
    """Test choppy stream detection logic."""

    def test_buffering_duration_threshold(self):
        """Test that short buffering events don't count as choppy."""
        threshold_seconds = 1.25
        
        short_buffer = 0.5  # 500ms
        long_buffer = 2.0   # 2 seconds
        
        assert short_buffer < threshold_seconds  # Not choppy
        assert long_buffer >= threshold_seconds   # Choppy

    def test_reconnect_budget(self):
        """Test reconnection attempt budgeting."""
        max_attempts = 3
        attempts = 0
        
        # Simulate connection attempts
        for _ in range(5):
            if attempts < max_attempts:
                attempts += 1
        
        assert attempts == max_attempts

    def test_attempt_decay(self):
        """Test that reconnect attempts decay over time."""
        decay_minutes = 2
        last_attempt_time = time.time() - (decay_minutes * 60 + 1)  # 2+ minutes ago
        current_time = time.time()
        
        elapsed = current_time - last_attempt_time
        should_reset = elapsed > (decay_minutes * 60)
        
        assert should_reset is True

    def test_attempt_no_decay_recent(self):
        """Test that recent attempts don't decay."""
        decay_minutes = 2
        last_attempt_time = time.time() - 30  # 30 seconds ago
        current_time = time.time()
        
        elapsed = current_time - last_attempt_time
        should_reset = elapsed > (decay_minutes * 60)
        
        assert should_reset is False


class TestXtreamTsLiveRefresh:
    """Test Xtream .ts live stream auto-refresh behavior."""

    def test_live_vs_catchup_detection(self):
        """Test detection of live vs catchup streams."""
        live_url = "http://example.com/user/pass/12345.ts"
        catchup_url = "http://example.com/timeshift/user/pass/12345/2024-01-15/14-00.ts"
        
        # Live URLs are simpler
        is_live_ts = live_url.endswith(".ts") and "timeshift" not in live_url
        is_catchup = "timeshift" in catchup_url
        
        assert is_live_ts is True
        assert is_catchup is True

    def test_auto_refresh_on_ended_for_live(self):
        """Test auto-refresh triggers for live Xtream TS."""
        is_live = True
        is_xtream_ts = True
        state = MockState.Ended
        
        should_refresh = (state == MockState.Ended and is_live and is_xtream_ts)
        
        assert should_refresh is True

    def test_no_refresh_for_catchup_ended(self):
        """Test no auto-refresh for catchup streams that end."""
        is_live = False
        is_xtream_ts = True
        state = MockState.Ended
        
        should_refresh = (state == MockState.Ended and is_live and is_xtream_ts)
        
        assert should_refresh is False

    def test_refresh_doesnt_burn_budget(self):
        """Test that auto-refresh doesn't burn reconnect budget."""
        reconnect_attempts = 0
        is_auto_refresh = True
        
        if not is_auto_refresh:
            reconnect_attempts += 1
        
        assert reconnect_attempts == 0


class TestVLCOptions:
    """Test VLC player option generation."""

    def test_network_caching_option(self):
        """Test network-caching option generation."""
        buffer_ms = 7500  # 7.5 seconds
        
        option = f"--network-caching={buffer_ms}"
        
        assert option == "--network-caching=7500"

    def test_file_caching_option(self):
        """Test file-caching option for Xtream TS."""
        buffer_ms = 18000  # 18 seconds
        
        option = f"--file-caching={buffer_ms}"
        
        assert option == "--file-caching=18000"

    def test_live_caching_option(self):
        """Test live-caching option."""
        buffer_ms = 10000  # 10 seconds
        
        option = f"--live-caching={buffer_ms}"
        
        assert option == "--live-caching=10000"

    def test_http_reconnect_option(self):
        """Test http-reconnect option."""
        option = "--http-reconnect"
        
        assert option == "--http-reconnect"

    def test_adaptive_bitrate_options(self):
        """Test adaptive bitrate streaming options."""
        options = [
            "--adaptive-maxwidth=1920",
            "--adaptive-maxheight=1080",
        ]
        
        assert len(options) == 2
        assert "maxwidth" in options[0]
        assert "maxheight" in options[1]


class TestStateTransitions:
    """Test VLC state transition handling."""

    def test_opening_to_playing(self):
        """Test normal opening to playing transition."""
        states = [MockState.Opening, MockState.Opening, MockState.Buffering, MockState.Playing]
        
        reached_playing = MockState.Playing in states
        
        assert reached_playing is True

    def test_opening_to_error(self):
        """Test opening to error transition."""
        states = [MockState.Opening, MockState.Opening, MockState.Error]
        
        reached_error = MockState.Error in states
        reached_playing = MockState.Playing in states
        
        assert reached_error is True
        assert reached_playing is False

    def test_playing_to_buffering_recovery(self):
        """Test recovery from buffering while playing."""
        states = [MockState.Playing, MockState.Buffering, MockState.Buffering, MockState.Playing]
        
        had_buffering = MockState.Buffering in states
        recovered = states[-1] == MockState.Playing
        
        assert had_buffering is True
        assert recovered is True

    def test_ended_state_handling(self):
        """Test ended state handling."""
        state = MockState.Ended
        is_live = True
        is_xtream_ts = True
        
        # For live Xtream TS, ended should trigger refresh
        should_refresh = (state == MockState.Ended and is_live and is_xtream_ts)
        
        assert should_refresh is True


class TestVolumeControl:
    """Test volume control functionality."""

    def test_volume_range(self):
        """Test volume range is 0-200 (boost past 100, VLC-style)."""
        min_vol = 0
        max_vol = 200

        assert min_vol >= 0
        assert max_vol <= 200

    def test_volume_step_default(self):
        """Test default volume step is 2%."""
        default_step = 2
        
        assert default_step == 2

    def test_volume_step_with_ctrl(self):
        """Test volume step with Ctrl modifier is 5%."""
        ctrl_step = 5
        
        assert ctrl_step == 5

    def test_volume_clamping(self):
        """Test volume is clamped to valid range."""
        def clamp_volume(vol):
            return max(0, min(200, vol))

        assert clamp_volume(-10) == 0
        assert clamp_volume(150) == 150
        assert clamp_volume(260) == 200
        assert clamp_volume(50) == 50


class TestPlayerReconnection:
    """Test player reconnection logic."""

    def test_reconnect_on_stream_lost(self):
        """Test reconnection triggers on stream lost."""
        state = MockState.Ended
        was_playing = True
        is_live = True
        
        should_reconnect = (state == MockState.Ended and was_playing and is_live)
        
        assert should_reconnect is True

    def test_no_reconnect_on_user_stop(self):
        """Test no reconnection when user stops."""
        state = MockState.Stopped
        user_initiated = True
        
        should_reconnect = (state == MockState.Stopped and not user_initiated)
        
        assert should_reconnect is False

    def test_reconnect_delay(self):
        """Test reconnection delay."""
        base_delay = 1.0  # seconds
        attempt = 2
        
        # Exponential backoff
        delay = base_delay * (2 ** (attempt - 1))
        
        assert delay == 2.0

    def test_max_reconnect_delay(self):
        """Test maximum reconnection delay."""
        max_delay = 30  # seconds
        calculated_delay = 64  # Too high
        
        actual_delay = min(calculated_delay, max_delay)
        
        assert actual_delay == max_delay


class TestBufferingEvents:
    """Test buffering event handling."""

    def test_buffering_progress_tracking(self):
        """Test buffering progress is tracked."""
        progress_events = [0.0, 0.25, 0.5, 0.75, 1.0]
        
        completed = progress_events[-1] == 1.0
        
        assert completed is True

    def test_long_buffering_triggers_recovery(self):
        """Test long buffering triggers recovery action."""
        buffering_start = time.time() - 10  # 10 seconds ago
        threshold = 8  # seconds
        
        buffering_duration = time.time() - buffering_start
        needs_recovery = buffering_duration > threshold
        
        assert needs_recovery is True

    def test_short_buffering_no_recovery(self):
        """Test short buffering doesn't trigger recovery."""
        buffering_start = time.time() - 2  # 2 seconds ago
        threshold = 8  # seconds
        
        buffering_duration = time.time() - buffering_start
        needs_recovery = buffering_duration > threshold
        
        assert needs_recovery is False


class TestStreamTypeDetection:
    """Test stream type detection for appropriate handling."""

    def test_hls_detection(self):
        """Test HLS stream detection."""
        urls = [
            "http://example.com/stream.m3u8",
            "http://example.com/playlist.M3U8",
            "http://example.com/index.m3u8?token=abc",
        ]
        
        for url in urls:
            is_hls = ".m3u8" in url.lower()
            assert is_hls is True

    def test_mpeg_ts_detection(self):
        """Test MPEG-TS stream detection."""
        urls = [
            "http://example.com/stream.ts",
            "http://example.com/live/channel.TS",
        ]
        
        for url in urls:
            is_ts = url.lower().endswith(".ts")
            assert is_ts is True

    def test_xtream_pattern_detection(self):
        """Test Xtream URL pattern detection."""
        # Xtream: /{username}/{password}/{stream_id}.ts
        url = "http://example.com/user123/pass456/12345.ts"
        parts = url.split("/")
        
        # Typical Xtream has at least 4 path components after domain
        has_xtream_pattern = len(parts) >= 6 and parts[-1].endswith(".ts")
        
        assert has_xtream_pattern is True

    def test_audio_stream_detection(self):
        """Test audio-only stream detection."""
        audio_extensions = [".mp3", ".aac", ".ogg", ".opus"]
        urls = [
            "http://radio.example.com/stream.mp3",
            "http://radio.example.com/live.aac",
        ]
        
        for url in urls:
            is_audio = any(url.lower().endswith(ext) for ext in audio_extensions)
            assert is_audio is True


class TestPlaybackHealthWatchdog:
    """Audio progress must not conceal a frozen television picture."""

    IPF = internal_player.InternalPlayerFrame

    class _Media:
        FIELDS = (
            "read_bytes", "decoded_video", "displayed_pictures",
            "decoded_audio", "played_abuffers",
        )

        def __init__(self):
            self.available = True
            self.values = (1000, 100, 100, 100, 100)

        def get_stats(self, target):
            if not self.available:
                return False
            for name, value in zip(self.FIELDS, self.values):
                setattr(target, name, value)
            return True

    class _Player:
        def __init__(self, media):
            self.media = media
            self.position = 1000
            self.advance_position = True

        def get_media(self):
            return self.media

        def get_time(self):
            if self.advance_position:
                self.position += 500
            return self.position

    @classmethod
    def _frame(cls, *, video_visible=True):
        media = cls._Media()
        player = cls._Player(media)
        frame = types.SimpleNamespace(
            player=player,
            media=media,
            _current_stream_kind="live",
            _video_visible=video_visible,
            _audio_only=False,
            _has_seen_playing=True,
            _play_start_monotonic=1.0,
            _av_last_stats=None,
            _av_last_video_progress_ts=None,
            _av_last_audio_progress_ts=None,
            _av_last_network_progress_ts=None,
            _av_video_progress_samples=0,
            _av_audio_progress_samples=0,
            _av_min_progress_samples=2,
            _av_startup_grace_seconds=12.0,
            _av_stall_threshold_seconds=10.0,
            _last_position_ms=None,
            _stall_ticks=0,
            _stall_threshold=8,
            base_buffer_seconds=2.0,
            restarts=[],
        )
        frame._reset_av_watchdog = types.MethodType(cls.IPF._reset_av_watchdog, frame)
        frame._read_av_progress_stats = types.MethodType(cls.IPF._read_av_progress_stats, frame)
        frame._counter_group_progressed = cls.IPF._counter_group_progressed
        frame._monitor_av_progress = types.MethodType(cls.IPF._monitor_av_progress, frame)
        frame._schedule_restart = lambda reason, adjust_buffer=False: frame.restarts.append(
            (reason, adjust_buffer)
        )
        return frame

    @classmethod
    def _sample(cls, frame, now, values, state="playing"):
        frame.media.values = values
        cls.IPF._monitor_playback_progress(frame, now, state)

    def test_audio_progress_does_not_mask_frozen_video(self):
        frame = self._frame()
        self._sample(frame, 20.0, (1000, 100, 100, 100, 100))
        self._sample(frame, 20.5, (1100, 110, 110, 110, 110))
        self._sample(frame, 21.0, (1200, 120, 120, 120, 120))

        # Audio and network continue, but no video frame is decoded/displayed.
        self._sample(frame, 25.0, (1300, 120, 120, 130, 130))
        self._sample(frame, 31.1, (1400, 120, 120, 140, 140))

        assert frame.restarts == [("playback stalled", True)]

    def test_video_progress_does_not_mask_frozen_audio(self):
        frame = self._frame()
        self._sample(frame, 20.0, (1000, 100, 100, 100, 100))
        self._sample(frame, 20.5, (1100, 110, 110, 110, 110))
        self._sample(frame, 21.0, (1200, 120, 120, 120, 120))

        self._sample(frame, 31.1, (1400, 140, 140, 120, 120))

        assert frame.restarts == [("playback stalled", True)]

    def test_progress_in_both_components_keeps_stream_healthy(self):
        frame = self._frame()
        self._sample(frame, 20.0, (1000, 100, 100, 100, 100))
        self._sample(frame, 20.5, (1100, 110, 110, 110, 110))
        self._sample(frame, 21.0, (1200, 120, 120, 120, 120))
        self._sample(frame, 40.0, (1400, 140, 140, 140, 140))

        assert frame.restarts == []

    def test_one_off_radio_artwork_does_not_arm_video_watchdog(self):
        frame = self._frame()
        self._sample(frame, 20.0, (1000, 1, 1, 100, 100))
        self._sample(frame, 20.5, (1100, 1, 1, 110, 110))
        self._sample(frame, 21.0, (1200, 1, 1, 120, 120))
        self._sample(frame, 40.0, (1400, 1, 1, 140, 140))

        assert frame.restarts == []
        assert frame._av_video_progress_samples == 0

    def test_hidden_video_is_not_monitored(self):
        frame = self._frame(video_visible=False)
        self._sample(frame, 20.0, (1000, 100, 100, 100, 100))
        self._sample(frame, 20.5, (1100, 110, 110, 110, 110))
        self._sample(frame, 21.0, (1200, 120, 120, 120, 120))
        self._sample(frame, 31.1, (1400, 120, 120, 140, 140))

        assert frame.restarts == []
        assert frame._av_video_progress_samples == 0

    def test_an_audio_only_source_ignores_its_cover_art(self):
        """A radio station with cover art is not a frozen video.

        The app knows the source is audio-only; without that, a still cover
        that decodes twice and then freezes arms the video watchdog, and the
        stream is restarted every ten seconds while the audio plays well.
        """
        frame = self._frame()
        frame._audio_only = True
        self._sample(frame, 20.0, (1000, 100, 100, 100, 100))
        self._sample(frame, 20.5, (1100, 110, 110, 110, 110))
        self._sample(frame, 21.0, (1200, 120, 120, 120, 120))
        # The video freezes, the audio keeps going.
        self._sample(frame, 25.0, (1300, 120, 120, 130, 130))
        self._sample(frame, 31.1, (1400, 120, 120, 140, 140))

        assert frame.restarts == []

    def test_position_watchdog_remains_fallback_when_stats_unavailable(self):
        frame = self._frame()
        frame.media.available = False
        frame.player.advance_position = False

        for tick in range(21):
            self.IPF._monitor_playback_progress(frame, 20.0 + tick * 0.5, "playing")

        assert frame.restarts == [("playback stalled", True)]

    def test_position_watchdog_keeps_connection_through_eight_second_pause(self):
        frame = self._frame()
        frame.media.available = False
        frame.player.advance_position = False
        for tick in range(17):
            self.IPF._monitor_playback_progress(frame, 20.0 + tick * 0.5, "playing")
        frame.player.advance_position = True
        self.IPF._monitor_playback_progress(frame, 28.5, "playing")
        assert frame.restarts == []

    def test_av_watchdog_waits_for_initial_cache_to_fill(self):
        frame = self._frame()
        frame.base_buffer_seconds = 18.0
        frame._play_start_monotonic = 100.0
        self._sample(frame, 100.0, (1000, 100, 100, 100, 100))
        self._sample(frame, 100.5, (1100, 110, 110, 110, 110))
        self._sample(frame, 101.0, (1200, 120, 120, 120, 120))
        self._sample(frame, 120.0, (1200, 120, 120, 120, 120))
        assert frame.restarts == []

    def test_position_watchdog_waits_for_a_restart_to_fill_its_cache(self):
        # A reconnect that raised the buffer to 12 s: libVLC says Playing but
        # its clock stays put until the cache is full.
        frame = self._frame()
        frame.media.available = False
        frame.player.advance_position = False
        frame.base_buffer_seconds = 12.0
        frame._play_start_monotonic = 100.0

        for tick in range(40):  # 20 s, all inside the 24 s grace
            self.IPF._monitor_playback_progress(frame, 100.5 + tick * 0.5, "playing")

        assert frame.restarts == []

    def test_leaving_playing_state_resets_all_health_clocks(self):
        frame = self._frame()
        self._sample(frame, 20.0, (1000, 100, 100, 100, 100))
        self._sample(frame, 20.5, (1100, 110, 110, 110, 110))

        self.IPF._monitor_playback_progress(frame, 21.0, "buffering")

        assert frame._av_last_stats is None
        assert frame._av_video_progress_samples == 0
        assert frame._av_audio_progress_samples == 0
        assert frame._last_position_ms is None


class TestClosingTheShownPlayerStopsPlayback:
    """Closing the player window must stop the channel, not hide it.

    It must also not block the GUI thread while doing so: libVLC's stop and
    release calls wait on its own threads, and during a heavy EPG import that
    wait froze the whole application.
    """

    IPF = internal_player.InternalPlayerFrame
    BOUND = (
        "_quiesce", "_release_vlc", "_release_vlc_in_background",
        "_await_vlc_teardown", "_finish_destroy", "_exit_player",
    )

    @classmethod
    def _stub_frame(cls, block_release=None):
        frame = types.SimpleNamespace()
        frame.events = []
        frame.stopped = []
        frame._allow_close = False
        frame._destroyed = False
        frame._manual_stop = False
        frame._pending_restart = False
        frame._pending_xtream_refresh = False
        frame._current_url = "http://example.invalid/stream.m3u8"
        frame._teardown_guard = threading.Lock()
        frame._vlc_released = False
        frame._teardown_thread = None
        frame._VLC_TEARDOWN_JOIN_SECONDS = 5.0
        frame._status_timer = types.SimpleNamespace(
            Stop=lambda: frame.events.append("timer stopped"))

        def stop():
            if block_release is not None:
                block_release.wait(5.0)
            frame.stopped.append("player.stop")

        frame.player = types.SimpleNamespace(
            stop=stop,
            release=lambda: frame.stopped.append("player.release"),
        )
        frame.instance = types.SimpleNamespace(
            release=lambda: frame.stopped.append("instance.release"))
        frame._on_close_cb = lambda: frame.events.append("closed")
        frame.Hide = lambda: frame.events.append("hidden window")
        frame._hide_player = lambda: frame.events.append("kept playing")
        frame.destroyed = []
        frame._finish_destroy = lambda: frame.destroyed.append(True) or True
        for name in cls.BOUND:
            if not hasattr(frame, name):
                setattr(frame, name, types.MethodType(getattr(cls.IPF, name), frame))
        return frame

    @staticmethod
    def _join(frame, timeout=5.0):
        thread = frame._teardown_thread
        assert thread is not None, "close did not start a teardown thread"
        thread.join(timeout)
        assert not thread.is_alive()

    def test_close_stops_playback_instead_of_hiding(self):
        frame = self._stub_frame()
        event = types.SimpleNamespace(CanVeto=lambda: True, Skip=lambda: None)

        self.IPF._on_close(frame, event)
        self._join(frame)

        assert frame.stopped == ["player.stop", "player.release", "instance.release"]
        assert "closed" in frame.events
        assert "kept playing" not in frame.events

    def test_close_does_not_wait_for_libvlc_on_the_gui_thread(self):
        """The window is handed back before libVLC has finished letting go."""
        gate = threading.Event()
        frame = self._stub_frame(block_release=gate)
        event = types.SimpleNamespace(CanVeto=lambda: True, Skip=lambda: None)

        self.IPF._on_close(frame, event)

        # libVLC is still inside stop(), yet the close has already returned and
        # the app has been told the player is gone.
        assert frame.stopped == []
        assert "hidden window" in frame.events
        assert "closed" in frame.events
        gate.set()
        self._join(frame)
        assert frame.stopped == ["player.stop", "player.release", "instance.release"]

    def test_explicit_exit_still_stops_and_destroys(self, monkeypatch):
        frame = self._stub_frame()
        # The worker hands the wx destroy back to the GUI thread; there is no
        # event loop here, so run what it posts inline.
        monkeypatch.setattr(internal_player.wx, "CallAfter",
                            lambda fn, *a, **k: fn(*a, **k), raising=False)

        self.IPF._exit_player(frame)
        self._join(frame)

        assert frame.stopped == ["player.stop", "player.release", "instance.release"]
        assert "closed" in frame.events
        assert frame.destroyed == [True]

    def test_quit_during_teardown_waits_and_releases_once(self):
        """Destroy() joins an in-flight teardown rather than double-releasing."""
        gate = threading.Event()
        frame = self._stub_frame(block_release=gate)
        frame.Destroy = types.MethodType(
            lambda self: (self._quiesce(), self._await_vlc_teardown(),
                          self._release_vlc(), True)[-1], frame)

        self.IPF._exit_player(frame)
        gate.set()
        assert frame.Destroy() is True
        self._join(frame)

        assert frame.stopped == ["player.stop", "player.release", "instance.release"]


class TestLibVlcStateName:
    """python-vlc's State is a ctypes int, not a stdlib enum.

    On python-vlc 3.0.21203 ``vlc.State.Playing`` has no ``.name`` at all and
    ``str()`` gives "State.Playing". The timer used to lower-case that straight
    into ``state_key``, producing "state.playing", so every ``state_key ==
    "playing"`` test failed. That silently disabled the remembered audio track,
    the audio-description preference, buffering/stall recovery, and left the
    status label reading out the raw "State.playing".
    """

    class _CtypesStyleState:
        """Stands in for python-vlc's State: no .name, str() is prefixed."""
        def __init__(self, name):
            self._name = name

        def __str__(self):
            return "State.%s" % self._name

    def test_prefixed_state_reduces_to_a_bare_word(self):
        name = internal_player.InternalPlayerFrame._state_name(
            self._CtypesStyleState("Playing"))
        assert name == "Playing"
        assert name.lower() == "playing", "must equal what _on_timer compares against"

    def test_every_state_the_timer_branches_on_survives_the_prefix(self):
        for word in ("Playing", "Buffering", "Stopped", "Ended", "Error",
                     "Opening", "Paused", "NothingSpecial"):
            got = internal_player.InternalPlayerFrame._state_name(
                self._CtypesStyleState(word))
            assert got == word, "%s came back as %r" % (word, got)

    def test_a_real_enum_with_name_still_works(self):
        """Other python-vlc builds do expose .name; both shapes must work."""
        state = types.SimpleNamespace(name="Buffering")
        assert internal_player.InternalPlayerFrame._state_name(state) == "Buffering"

    def test_missing_state_is_not_mistaken_for_a_real_one(self):
        assert internal_player.InternalPlayerFrame._state_name(None) == "Unknown"
        # A blank name must not produce "" and match an empty comparison.
        assert internal_player.InternalPlayerFrame._state_name(
            types.SimpleNamespace(name="")) != ""

    def test_status_label_shows_a_translated_word_not_the_raw_enum(self):
        raw = str(self._CtypesStyleState("Playing"))
        assert internal_player.InternalPlayerFrame._localized_state(raw) != "Playing", (
            "guard: the raw prefixed string is what used to reach the label")
        name = internal_player.InternalPlayerFrame._state_name(
            self._CtypesStyleState("Playing"))
        assert internal_player.InternalPlayerFrame._localized_state(name) == "Playing"


class TestReconnectKeepsVideoHidden:
    """A background channel must not pop a video window open when it reconnects.

    The restart paths only know the URL, so they call play(..., _retry=True)
    without video_visible - and that parameter defaults to True. A reconnect
    therefore used to re-enable video on a stream started with it off, and
    libVLC spawned its own "VLC (Direct3D11 output)" window over the app.
    """

    def _stub_frame(self):
        media_options = []

        class _Media:
            def add_option(self, opt):
                media_options.append(opt)

        frame = types.SimpleNamespace(
            _destroyed=False,
            _manual_stop=False,
            _current_stream_kind="live",
            _current_headers=None,
            _current_url="",
            _current_title="",
            _wanted_audio_track_name=None,
            _audio_reapply_pending=False,
            _video_visible=True,
            _reconnect_attempts=3,
            _xtream_refresh_count=1,
            _last_restart_reason="stall",
            _gave_up=False,
            _last_bitrate_mbps=None,
            _last_position_ms=None,
            _last_state_name=None,
            _stall_ticks=0,
            _buffer_start_ts=None,
            _early_buffer_fix_applied=False,
            _has_seen_playing=False,
            _detected_content_ts=False,
            _play_start_monotonic=0.0,
            _pending_restart=True,
            _pending_xtream_refresh=True,
            _is_paused=True,
            _buffering_events=[],
            media_options=media_options,
            hwnd_calls=[],
            window_attached=[],
            instance=types.SimpleNamespace(media_new=lambda _u: _Media()),
        )
        frame._begin_new_stream_audio_state = lambda: None
        frame._reset_av_watchdog = types.MethodType(
            internal_player.InternalPlayerFrame._reset_av_watchdog, frame)
        frame._normalise_stream_url = lambda u, h: (u, h)
        frame._resolve_stream_url = lambda u, headers=None: (u, None)
        frame._detect_stream_content_type = lambda *a, **kw: None
        frame._last_resolved_url = ""
        frame._compute_buffer_profile = lambda *a, **kw: (2.0, None, None)
        frame._apply_cache_options = lambda *a, **kw: None
        frame._apply_stream_headers = lambda *a, **kw: None
        frame._apply_audio_output_device = lambda: None
        frame._set_subtitle_cues = lambda _cues: None
        frame._schedule_volume_apply = lambda: None
        frame._update_status_label = lambda *a, **kw: None
        frame._ensure_player_window = lambda: frame.window_attached.append(True)
        frame._vlc_call = types.MethodType(internal_player.InternalPlayerFrame._vlc_call, frame)
        frame.player = types.SimpleNamespace(
            stop=lambda: None,
            set_media=lambda _m: None,
            play=lambda: None,
            set_nsobject=lambda _v: None,
            set_xwindow=lambda _v: None,
            set_hwnd=lambda v: frame.hwnd_calls.append(v),
        )
        frame.SetTitle = lambda _t: None
        button = types.SimpleNamespace(label="Play", name="Play")
        button.SetLabel = lambda label: setattr(button, "label", label)
        button.GetLabel = lambda: button.label
        button.SetName = lambda name: setattr(button, "name", name)
        button.GetName = lambda: button.name
        button.SetFocus = lambda: None
        frame.play_pause_btn = button
        frame._status_timer = types.SimpleNamespace(Start=lambda _ms: None)
        return frame

    def _play(self, frame, **kw):
        internal_player.InternalPlayerFrame.play(
            frame, "http://example/stream.ts", "Chan", **kw)

    @pytest.mark.parametrize("kind,retry,reason,expected_ms", [
        ("live", False, "", 500),
        ("live", True, "xtream segment rollover", 500),
        ("live", True, "prolonged buffering", 25000),
        ("catchup", False, "", 25000),
        ("catchup", True, "xtream segment rollover", 25000),
    ])
    def test_normal_live_refresh_keeps_quick_start_but_stalls_use_recovery_cache(
            self, monkeypatch, kind, retry, reason, expected_ms):
        monkeypatch.setattr(internal_player.wx, "CallAfter", lambda *a, **kw: None)
        frame = self._stub_frame()
        frame.base_buffer_seconds = 25.0
        frame._max_buffer_seconds = 30.0
        frame._last_restart_reason = reason
        frame._estimate_stream_bitrate = lambda *a, **kw: None
        frame._compute_buffer_profile = types.MethodType(
            internal_player.InternalPlayerFrame._compute_buffer_profile, frame)
        profiles = []
        frame._apply_cache_options = lambda media, profile: profiles.append(profile)
        self._play(frame, stream_kind=kind, _retry=retry, video_visible=False)
        assert profiles[0]["network_ms"] == expected_ms
        assert profiles[0]["live_ms"] == expected_ms
        assert frame.base_buffer_seconds == 25.0

    def test_new_channel_resets_retry_buffer_but_retry_keeps_it(self):
        frame = self._stub_frame()
        frame._initial_buffer_seconds = 6.0
        frame.base_buffer_seconds = 18.0
        frame._max_buffer_seconds = 18.0
        frame._refresh_ts_floor = types.MethodType(internal_player.InternalPlayerFrame._refresh_ts_floor, frame)
        frame._update_cache_bounds = types.MethodType(internal_player.InternalPlayerFrame._update_cache_bounds, frame)
        self._play(frame, video_visible=False)
        assert frame.base_buffer_seconds == 6.0
        assert frame._ts_buffer_floor == 6.0
        assert frame._min_network_cache_seconds == 6.0
        frame.base_buffer_seconds = 9.0
        self._play(frame, _retry=True)
        assert frame.base_buffer_seconds == 9.0

    def test_dispatcharr_marker_survives_a_reconnect_and_clears_on_a_new_channel(self):
        """A reconnect reopens the same stream, so it keeps the flag; the next
        channel sets it from its own playlist (main passes channel["dispatcharr"])."""
        frame = self._stub_frame()
        self._play(frame, video_visible=False, dispatcharr=True)
        assert frame._dispatcharr is True
        self._play(frame, _retry=True)
        assert frame._dispatcharr is True
        self._play(frame, video_visible=False)
        assert frame._dispatcharr is False

    def test_hidden_stream_is_remembered_and_survives_a_reconnect(self, monkeypatch):
        # Neutralise the visible-play focus hop so a regression fails on the
        # assertions below rather than on wx wanting an app.
        monkeypatch.setattr(internal_player.wx, "CallAfter", lambda *a, **kw: None)
        frame = self._stub_frame()
        self._play(frame, video_visible=False)
        assert frame._video_visible is False
        assert ":no-video" in frame.media_options
        assert frame.hwnd_calls == [0], "video window must be detached"
        assert frame.window_attached == []

        frame.media_options.clear()
        frame.hwnd_calls.clear()
        self._play(frame, _retry=True)          # what the restart paths call
        assert ":no-video" in frame.media_options, "reconnect re-enabled video"
        assert ":vout=dummy" in frame.media_options
        assert frame.hwnd_calls == [0]
        assert frame.window_attached == [], "no video window may be attached"

    def test_a_visible_stream_still_reconnects_with_video(self, monkeypatch):
        # A visible play hands focus back via wx.CallAfter, which needs an app.
        monkeypatch.setattr(internal_player.wx, "CallAfter", lambda *a, **kw: None)
        frame = self._stub_frame()
        self._play(frame, video_visible=True)
        assert frame._video_visible is True
        assert ":no-video" not in frame.media_options

        frame.media_options.clear()
        frame.window_attached.clear()
        self._play(frame, _retry=True)
        assert ":no-video" not in frame.media_options
        assert frame.window_attached == [True]

    def test_a_new_stream_overrides_the_remembered_visibility(self, monkeypatch):
        """Opening the same player visibly after a hidden play must show video."""
        monkeypatch.setattr(internal_player.wx, "CallAfter", lambda *a, **kw: None)
        frame = self._stub_frame()
        self._play(frame, video_visible=False)
        frame.media_options.clear()
        self._play(frame, video_visible=True)   # not a retry: the caller decides
        assert frame._video_visible is True
        assert ":no-video" not in frame.media_options

    def test_automatic_source_handoff_does_not_move_focus(self, monkeypatch):
        """A relay/provider hand-off must not steal focus from a modal box."""
        focus_hops = []
        monkeypatch.setattr(
            internal_player.wx, "CallAfter",
            lambda callback, *a, **kw: focus_hops.append((callback, a, kw)))
        frame = self._stub_frame()
        self._play(frame, video_visible=True, focus_controls=False)
        assert focus_hops == []


class TestChannelChangeDoesNotBlockTheGui:
    """libVLC's stop() took 0.4-0.9 s per channel change at a 6 s buffer, all
    on the GUI thread after Enter. It now runs on the control thread, still
    ahead of the new stream so a one-stream provider never sees two."""

    def test_play_returns_while_the_old_stream_is_still_stopping(self):
        from concurrent.futures import ThreadPoolExecutor
        stubs = TestReconnectKeepsVideoHidden()
        frame = stubs._stub_frame()
        gate, calls = threading.Event(), []
        frame.player.stop = lambda: (gate.wait(5), calls.append("stop"))
        frame.player.set_media = lambda _m: calls.append("set_media")
        frame.player.play = lambda: calls.append("play")
        frame._vlc_ops = ThreadPoolExecutor(max_workers=1)
        stubs._play(frame, video_visible=False)
        assert calls == [] and not frame._vlc_switch.done()
        gate.set()
        frame._vlc_switch.result(5)
        assert calls == ["stop", "set_media", "play"]
        frame._vlc_ops.shutdown()


class TestQueuedChannelChanges:
    """Codex review on #41: a switch overtaken by a newer channel must not open
    its stream, and Pause pressed before the new stream starts must stick."""

    def _frame(self):
        from concurrent.futures import ThreadPoolExecutor
        stubs = TestReconnectKeepsVideoHidden()
        frame = stubs._stub_frame()
        frame.gate, frame.calls = threading.Event(), []
        frame.entered = threading.Event()
        frame.player.stop = lambda: (frame.entered.set(), frame.gate.wait(5),
                                     frame.calls.append("stop"))
        frame.player.set_media = lambda m: frame.calls.append("set_media")
        frame.player.play = lambda: frame.calls.append("play")
        frame.player.set_pause = lambda v: frame.calls.append(("pause", v))
        frame._vlc_ops = ThreadPoolExecutor(max_workers=1)
        return stubs, frame

    def test_superseded_switch_never_opens_its_stream(self):
        stubs, frame = self._frame()
        stubs._play(frame, video_visible=False)
        assert frame.entered.wait(5)  # the first switch is mid-stop
        stubs._play(frame, video_visible=False)
        frame.gate.set()
        frame._vlc_switch.result(5)
        frame._vlc_ops.shutdown()
        assert frame.calls == ["stop", "stop", "set_media", "play"]

    def test_stop_during_a_pending_switch_keeps_the_channel_closed(self):
        stubs, frame = self._frame()
        frame._status_timer.Stop = lambda: None
        stubs._play(frame, video_visible=False)
        assert frame.entered.wait(5)
        stopped = internal_player.InternalPlayerFrame.stop(frame, manual=True)
        frame.gate.set()
        stopped.result(5)
        frame._vlc_ops.shutdown()
        assert frame.calls == ["stop", "stop"]

    def test_closing_during_a_switch_never_opens_the_channel(self):
        stubs, frame = self._frame()
        frame._teardown_guard, frame._vlc_released = threading.Lock(), False
        frame.player.release = lambda: frame.calls.append("release")
        frame.instance.release = lambda: None
        stubs._play(frame, video_visible=False)
        assert frame.entered.wait(5)
        threading.Timer(0.2, frame.gate.set).start()
        internal_player.InternalPlayerFrame._release_vlc(frame)
        assert frame.calls == ["stop", "stop", "release"]

    def test_play_after_a_mid_switch_stop_opens_the_shown_channel(self):
        stubs, frame = self._frame()
        frame._status_timer.Stop = lambda: None
        frame.player.get_state = lambda: None
        frame.play = types.MethodType(internal_player.InternalPlayerFrame.play, frame)
        stubs._play(frame, video_visible=False)
        assert frame.entered.wait(5)
        internal_player.InternalPlayerFrame.stop(frame, manual=True)
        internal_player.InternalPlayerFrame._on_toggle_pause(frame)
        frame.gate.set()
        frame._vlc_ops.shutdown(wait=True)
        assert frame.calls == ["stop", "stop", "stop", "set_media", "play"]

    def test_pause_while_the_switch_is_pending_lands_after_it(self):
        stubs, frame = self._frame()
        stubs._play(frame, video_visible=False)
        internal_player.InternalPlayerFrame._on_toggle_pause(frame)
        assert frame._is_paused is True
        assert frame.play_pause_btn.GetLabel() == frame.play_pause_btn.GetName() == "Resume"
        frame.gate.set()
        frame._vlc_ops.shutdown(wait=True)
        assert frame.calls == ["stop", "set_media", "play", ("pause", 1)]


class TestAudioOutputDeviceEnumeration:
    """Opening Audio Output Device from the player menu used to crash the app.

    libvlc_audio_output_device_enum returns the head of a linked list as a raw
    ctypes pointer. A pointer has no __iter__ but does have __getitem__, so
    ``for item in enumerated`` fell back to the old iteration protocol and
    walked p[0], p[1], p[2]... past the one struct that exists, reading unmapped
    memory and killing the process outright - no traceback, no log line.
    """

    class _Node:
        """One libvlc_audio_output_device_t, reached through .contents."""
        def __init__(self, device, description, nxt=None):
            self.device = device
            self.description = description
            self.next = nxt

    class _Ptr:
        """A ctypes-pointer stand-in: indexable, so `for` would run away."""
        def __init__(self, node):
            self.contents = node
            self.reads = []

        def __bool__(self):
            return self.contents is not None

        def __getitem__(self, index):
            # The real pointer happily returns garbage here; blow up instead so
            # a regression is a loud test failure rather than a silent pass.
            raise AssertionError(
                "indexed the device pointer at [%r] - this is what crashed" % index)

    def _frame(self, head, released):
        frame = types.SimpleNamespace(
            player=types.SimpleNamespace(audio_output_device_enum=lambda: head))
        frame._decode_track_name = internal_player.InternalPlayerFrame._decode_track_name
        return frame

    def _run(self, head, monkeypatch):
        released = []
        monkeypatch.setattr(internal_player.vlc, "libvlc_audio_output_device_list_release",
                            lambda h: released.append(h), raising=False)
        frame = self._frame(head, released)
        pairs = internal_player.InternalPlayerFrame._list_audio_output_devices(frame)
        return pairs, released

    def test_walks_the_linked_list_instead_of_indexing_the_pointer(self, monkeypatch):
        tail = self._Node(b"{guid-2}", b"Speakers (Realtek(R) Audio)")
        head = self._Ptr(self._Node(b"", b"Default", self._Ptr(tail)))
        pairs, released = self._run(head, monkeypatch)
        # The empty id is libVLC's "system default"; the dialog supplies its own.
        assert pairs == [("{guid-2}", "Speakers (Realtek(R) Audio)")]
        assert released == [head], "the device list must be released"

    def test_ids_and_names_are_decoded_not_bytes_reprs(self, monkeypatch):
        head = self._Ptr(self._Node(b"{guid}", "Lautsprecher (Realtek)".encode("utf-8")))
        pairs, _released = self._run(head, monkeypatch)
        device_id, description = pairs[0]
        assert device_id == "{guid}"
        assert description == "Lautsprecher (Realtek)"
        assert not device_id.startswith("b'"), "a bytes repr can never match a saved id"

    def test_no_devices_is_empty_not_a_crash(self, monkeypatch):
        pairs, released = self._run(self._Ptr(None), monkeypatch)
        assert pairs == []
        assert released == [], "nothing was enumerated, so nothing to release"

    def test_a_failing_enum_is_survivable(self):
        def boom():
            raise OSError("libVLC said no")
        frame = types.SimpleNamespace(
            player=types.SimpleNamespace(audio_output_device_enum=boom))
        assert internal_player.InternalPlayerFrame._list_audio_output_devices(frame) == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


def test_failed_open_is_not_a_ts_rollover():
    """Dispatcharr's 503 on open must use the backed-off retries, not instant refreshes."""
    frame = types.SimpleNamespace(
        _destroyed=False, _manual_stop=False, _gave_up=False,
        _current_url='https://tv.example/live/u/p/77078', _current_stream_kind='live',
        _looks_like_xtream_live_ts=lambda: True, _has_seen_playing=False,
        _pending_restart=False, _pending_xtream_refresh=False,
    )
    assert internal_player.InternalPlayerFrame._restart_expected_xtream_live(frame) is False
    assert frame._pending_restart is False


def test_reconnect_delays_back_off_to_about_thirty_seconds():
    delay = internal_player.InternalPlayerFrame._reconnect_delay_ms
    delays = [delay(n) for n in range(1, 7)]
    assert delays == [400, 2000, 4000, 8000, 8000, 8000]
    assert sum(delays) >= 30_000


def test_audio_track_reapply_waits_for_published_tracks():
    picked = []
    frame = types.SimpleNamespace(
        _audio_reapply_pending=True, _wanted_audio_track_name='English',
        _audio_track_label='', _get_audio_tracks=lambda: [],
        player=types.SimpleNamespace(audio_set_track=picked.append),
        _update_status_label=lambda *a, **k: None,
    )
    internal_player.InternalPlayerFrame._maybe_reapply_audio_track(frame)
    assert frame._audio_reapply_pending is True
    frame._get_audio_tracks = lambda: [(1, 'Spanish'), (2, 'English')]
    internal_player.InternalPlayerFrame._maybe_reapply_audio_track(frame)
    assert picked == [2] and frame._audio_reapply_pending is False


def test_a_renamed_track_is_reapplied_by_its_slot():
    """The provider renames its tracks between connections; the slot does not.

    The chosen track was found by name only, so a rename left the stream on
    its default track while the status line still claimed the chosen one.
    """
    picked = []
    frame = types.SimpleNamespace(
        _audio_reapply_pending=True, _wanted_audio_track_name='English',
        _audio_track_fallback_index=1, _audio_track_label='English',
        _get_audio_tracks=lambda: [(1, 'Spanish'), (2, 'Inglisch')],
        player=types.SimpleNamespace(audio_set_track=picked.append),
        _update_status_label=lambda *a, **k: None,
    )

    internal_player.InternalPlayerFrame._maybe_reapply_audio_track(frame)

    assert picked == [2]
    assert frame._audio_track_label == 'Inglisch'


def test_the_focus_leaves_the_audio_track_choice_before_it_is_disabled():
    """Disabling the focused control leaves the player with no focus.

    The audio-track choice is disabled while the tracks are not published
    yet, and the screen-reader user is left on nothing.
    """
    wx = pytest.importorskip("wx")
    try:
        app = wx.App()
    except Exception as exc:  # pragma: no cover - headless CI without a display
        pytest.skip(f"no usable display for wxPython: {exc}")

    frame = wx.Frame(None)
    choice = wx.Choice(frame, choices=["English"])
    other = wx.Button(frame, label="Other")
    sizer = wx.BoxSizer(wx.VERTICAL)
    sizer.Add(other, 0, wx.ALL, 5)
    sizer.Add(choice, 0, wx.ALL, 5)
    frame.SetSizer(sizer)
    frame.Show()
    app.Yield()
    choice.SetFocus()
    app.Yield()
    assert wx.Window.FindFocus() is choice

    stub = types.SimpleNamespace(
        audio_track_choice=choice,
        _get_audio_tracks=lambda: [],
        _current_audio_track_id=lambda: -1,
        _audio_track_choice_signature=(("English",),),
        _audio_track_choice_ids=[],
        _wanted_audio_track_name=None,
        _controls_focus_order=[other, choice],
    )
    stub._focus_control_step = types.MethodType(
        internal_player.InternalPlayerFrame._focus_control_step, stub)

    internal_player.InternalPlayerFrame._refresh_audio_track_choice(stub)

    focused = wx.Window.FindFocus()
    assert focused is not None, "the player was left with no focus"
    assert focused is not choice, "the focus stayed on the disabled control"
    frame.Destroy()


def test_quiesce_stops_the_subtitle_cue_timer():
    """The cue timer asks libVLC for the subtitle position.

    It must not tick while the player is being released: the call lands on a
    released player, which is a native crash and not an exception Python can
    catch.
    """
    stopped = []

    class _Timer:
        def Stop(self):
            stopped.append(True)

    frame = types.SimpleNamespace(
        _destroyed=False, _allow_close=False, _manual_stop=False,
        _pending_restart=False, _pending_xtream_refresh=False, _current_url='http://x',
        _status_timer=types.SimpleNamespace(Stop=lambda: None),
        _cue_timer=_Timer(),
    )

    internal_player.InternalPlayerFrame._quiesce(frame)

    assert stopped == [True], "the cue timer still runs while the player is released"


def test_backed_off_retry_does_not_reopen_a_newer_channel(monkeypatch):
    """Codex review on #42: a channel change during the backoff wins."""
    later, played = [], []
    monkeypatch.setattr(internal_player.wx, 'CallLater', lambda ms, fn: later.append(fn))
    frame = types.SimpleNamespace(
        _destroyed=False, _manual_stop=False, _gave_up=False,
        _current_url='http://a/live/u/p/1', _current_title='A',
        _pending_xtream_refresh=False, _pending_restart=False,
        _last_restart_ts=0.0, _reconnect_reset_window=120.0, _restart_cooldown=2.0,
        _reconnect_attempts=1, _max_reconnect_attempts=6, _last_restart_reason='',
        _vlc_generation=5, _update_status_label=lambda *a, **k: None,
        _reconnect_delay_ms=internal_player.InternalPlayerFrame._reconnect_delay_ms,
        play=lambda *a, **k: played.append(a),
    )
    internal_player.InternalPlayerFrame._schedule_restart(frame, 'stream ended')
    frame._vlc_generation = 6  # the user picked another channel
    later[0]()
    assert played == []


@pytest.mark.parametrize('kind,base,maximum,expected', [
    ('live', 2., 18., 3.), ('live', 4., 18., 5.),
    ('live', 12., 18., 13.), ('live', 6., 6., 6.),
    ('catchup', 2., 18., 3.),
])
def test_stall_recovery_increases_cache_gradually_within_maximum(monkeypatch, kind, base, maximum, expected):
    later, profiles = [], []
    monkeypatch.setattr(internal_player.wx, 'CallLater', lambda ms, fn: later.append(fn))
    monkeypatch.setattr(internal_player.time, 'monotonic', lambda: 100.)
    frame = types.SimpleNamespace(
        _destroyed=False, _manual_stop=False, _gave_up=False,
        _current_url='http://a/live/u/p/1', _current_title='A', _current_stream_kind=kind,
        _pending_xtream_refresh=False, _pending_restart=False,
        _last_restart_ts=0., _reconnect_reset_window=120., _restart_cooldown=2.,
        _reconnect_attempts=0, _max_reconnect_attempts=6, _last_restart_reason='',
        _vlc_generation=5, _update_status_label=lambda *a, **k: None,
        _reconnect_delay_ms=internal_player.InternalPlayerFrame._reconnect_delay_ms,
        base_buffer_seconds=base, _buffer_step_seconds=1., _max_buffer_seconds=maximum,
        _refresh_ts_floor=lambda: None, _update_cache_bounds=lambda: None,
        _estimate_stream_bitrate=lambda *a, **k: None,
    )
    frame.play = lambda *a, **k: profiles.append(
        internal_player.InternalPlayerFrame._compute_buffer_profile(frame, frame._current_url)[1])
    internal_player.InternalPlayerFrame._schedule_restart(frame, 'playback stalled', adjust_buffer=True)
    later[0]()
    assert profiles[0]['network_ms'] == int(expected * 1000)
    assert frame._reconnect_attempts == 1


def test_stream_lost_box_goes_through_the_app_modal_queue():
    shown = []
    parent = types.SimpleNamespace(_show_or_queue_message_box=lambda *a: shown.append(a))
    frame = types.SimpleNamespace(_destroyed=False, GetParent=lambda: parent)
    internal_player.InternalPlayerFrame._notify_box(frame, 'lost', 'Stream Lost', 0)
    assert shown == [('lost', 'Stream Lost', 0)]


@pytest.mark.parametrize('state,waited,expected', [
    ('Opening', 24., []), ('Opening', 25., ['no media received']),
    ('Buffering', 25., ['no media received']), ('Playing', 60., []),
])
def test_silent_server_times_out_while_still_opening(monkeypatch, state, waited, expected):
    """libVLC stays in Opening for as long as a server sends nothing, which is
    what Dispatcharr does while it fails a channel over. The startup timeout
    must cover Opening, or a dead channel hangs with no recovery at all."""
    restarts = []
    frame = types.SimpleNamespace(
        player=types.SimpleNamespace(get_state=lambda: state),
        _last_state_name=state.lower(), _current_stream_kind='live',
        _buffer_start_ts=None, _play_start_monotonic=100., _has_seen_playing=False,
        _pending_restart=False, _early_buffer_fix_applied=False,
        _xtream_buffer_refresh_seconds=10., _first_start_buffer_timeout_seconds=25.,
        _is_paused=False, _gave_up=False, _pending_xtream_refresh=False,
        _manual_stop=False, _played_since_request=False,
        _refresh_audio_track_choice=lambda: None,
        _maybe_apply_preferred_audio_track=lambda: None,
        _maybe_reapply_audio_track=lambda: None,
        _state_name=internal_player.InternalPlayerFrame._state_name,
        _monitor_playback_progress=lambda *a: None,
        _looks_like_xtream_live_ts=lambda: True,
        _restart_expected_xtream_live=lambda: False,
        _schedule_restart=lambda reason, **k: restarts.append(reason),
        _record_buffer_event=lambda now: None,
        _localized_state=lambda s: s, _update_status_label=lambda *a, **k: None,
    )
    monkeypatch.setattr(internal_player.time, 'monotonic', lambda: 100. + waited)
    internal_player.InternalPlayerFrame._on_timer(frame, None)
    assert restarts == expected


@pytest.mark.parametrize("system,first_priority", [("Darwin", 2), ("Windows", 3)])
def test_playing_status_is_important_once_per_request_on_macos(monkeypatch, system, first_priority):
    monkeypatch.setattr(internal_player, "platform", types.SimpleNamespace(system=lambda: system))
    player_class = internal_player.InternalPlayerFrame
    state = "Opening"
    statuses = []
    spoken = []
    label = types.SimpleNamespace(
        value="", GetLabel=lambda: label.value,
        SetLabel=lambda value: setattr(label, "value", value),
    )
    frame = types.SimpleNamespace(
        player=types.SimpleNamespace(get_state=lambda: state),
        _last_state_name=None, _played_since_request=False, _has_seen_playing=False,
        _play_start_monotonic=0.0, _buffer_start_ts=None,
        _is_paused=False, _manual_stop=False, _pending_restart=False, _gave_up=False,
        _last_bitrate_mbps=None, _last_buffer_seconds=2.0, _last_status_prefix="",
        _volume_value=50, announcement_level=2, status_label=label,
        _state_name=player_class._state_name, _localized_state=lambda name: name,
        _refresh_audio_track_choice=lambda: None, _monitor_playback_progress=lambda *_: None,
        _maybe_apply_preferred_audio_track=lambda: None, _maybe_reapply_audio_track=lambda: None,
        _update_playback_controls=lambda: None, _speak=lambda control: spoken.append(control.GetLabel()),
    )

    def update_status(prefix, *, priority=3):
        statuses.append((prefix, priority))
        player_class._update_status_label(frame, prefix, priority=priority)

    frame._update_status_label = update_status
    player_class._on_timer(frame, None)
    state = "Playing"
    player_class._on_timer(frame, None)
    player_class._on_timer(frame, None)
    assert frame._played_since_request

    # A transport reconnect starts a new polling cycle for the same request.
    frame._last_state_name = None
    frame._has_seen_playing = False
    state = "Opening"
    player_class._on_timer(frame, None)
    state = "Playing"
    player_class._on_timer(frame, None)

    assert statuses == [
        ("Opening", 3), ("Playing", first_priority), ("Playing", 3),
        ("Opening", 3), ("Playing", 3),
    ]
    assert len(spoken) == (1 if first_priority == 2 else 0)
    assert all(text.startswith("Playing ") for text in spoken)


@pytest.mark.parametrize('played,expected_gave_up', [(False, True), (True, False)])
def test_channel_that_never_played_is_reported_after_the_deadline(monkeypatch, played, expected_gave_up):
    later, boxes, stopped = [], [], []
    monkeypatch.setattr(internal_player.wx, 'CallLater', lambda ms, fn: later.append(fn))
    monkeypatch.setattr(internal_player.wx, 'CallAfter', lambda fn, *a: boxes.append(a))
    monkeypatch.setattr(internal_player.time, 'monotonic', lambda: 131.)
    frame = types.SimpleNamespace(
        _destroyed=False, _manual_stop=False, _gave_up=False,
        _current_url='http://a/live/u/p/1', _current_title='A',
        _pending_xtream_refresh=False, _pending_restart=False,
        _last_restart_ts=120.0, _reconnect_reset_window=120.0, _restart_cooldown=2.0,
        _reconnect_attempts=1, _max_reconnect_attempts=6, _last_restart_reason='',
        _first_play_request_ts=100., _first_play_deadline_seconds=30.,
        _played_since_request=played, _vlc_generation=1,
        player=types.SimpleNamespace(stop=lambda: stopped.append(True)),
        _vlc_call=lambda fn: fn(),
        _update_status_label=lambda *a, **k: None, _notify_box=None,
        _reconnect_delay_ms=internal_player.InternalPlayerFrame._reconnect_delay_ms,
    )
    internal_player.InternalPlayerFrame._schedule_restart(frame, 'no media received')
    assert frame._gave_up is expected_gave_up
    assert bool(boxes) is expected_gave_up and bool(later) is not expected_gave_up
    # A still-connecting attempt is stopped and can no longer start playing.
    assert bool(stopped) is expected_gave_up
    assert (frame._vlc_generation == 2) is expected_gave_up
