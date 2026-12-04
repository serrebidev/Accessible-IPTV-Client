"""Tests for catch-up URL construction in main.IPTVClient.

Covers both catch-up styles found in the wild:

* path style (``catchup="default"``, ``catchup-source="/<stream-id>"``),
* EPG template style (``catchup="append"``, ``catchup-source="?utc=${start}&lutc=${timestamp}"``),
  as shipped by teleelevidenie.com, which the old builder mangled into a
  relative path and got 403 from.
"""

import datetime
import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402


def test_enter_on_epg_result_without_archive_plays_live():
    channel = {"name": "SKY WITNESS", "url": "https://tv.example/live/76879"}
    launched = []
    client = SimpleNamespace(
        channel_list=SimpleNamespace(GetSelection=lambda: 0),
        displayed=[{"type": "epg", "data": {"show_title": "Old show"}}],
        _find_channel_for_epg=lambda _show: channel,
        _channel_has_catchup=lambda _channel: False,
        _resolve_live_url=lambda ch: ch["url"],
        _resolve_show_url=lambda *_args: (_ for _ in ()).throw(AssertionError("archive requested")),
        _terminate_media_probe=lambda _channel: None,
        _launch_stream=lambda *args, **kwargs: launched.append((args, kwargs)),
        show_player_on_enter=True,
    )
    main.IPTVClient.play_selected(client)
    assert launched[0][0][:2] == (channel["url"], "SKY WITNESS")
    assert launched[0][1]["stream_kind"] == "live"


def test_current_epg_result_with_archive_metadata_still_plays_as_live():
    channel = {"name": "SKY WITNESS", "url": "https://tv.example/live/76879"}
    launched = []
    client = SimpleNamespace(
        channel_list=SimpleNamespace(GetSelection=lambda: 0),
        displayed=[{"type": "epg", "data": {"show_title": "Current show"}}],
        _find_channel_for_epg=lambda _show: channel,
        _channel_has_catchup=lambda _channel: True,
        _resolve_show_url=lambda ch, _show: (ch["url"], False),
        _terminate_media_probe=lambda _channel: None,
        _launch_stream=lambda *args, **kwargs: launched.append((args, kwargs)),
        show_player_on_enter=True,
    )
    main.IPTVClient.play_selected(client)
    assert launched[0][0][:2] == (channel["url"], "SKY WITNESS")
    assert launched[0][1]["stream_kind"] == "live"


def test_teleelevidenie_hosts_share_one_connection_key():
    assert main.single_stream_provider_key(
        "https://my.teleelevidenie.com/play/mpegts-token|User-Agent=Mozilla") == "teleelevidenie.com"
    assert main.single_stream_provider_key("https://cdn.example.invalid/live.ts") == ""


def _client():
    return SimpleNamespace(
        _extract_stream_id=lambda url: main.IPTVClient._extract_stream_id(None, url)
    )


def _utc(*args):
    return datetime.datetime(*args, tzinfo=datetime.timezone.utc)


START = _utc(2026, 9, 6, 12, 0, 0)
END = _utc(2026, 9, 6, 13, 0, 0)


@pytest.mark.parametrize('metadata, supported, in_window', [
    ('catchup="default" catchup-days="inf"', True, True),
    ('catchup="default" catchup-days="inf" timeshift="2"', True, False),
    ('catchup="default" catchup-days="1000000000"', True, True),
    ('catchup="default" catchup-days="4"', True, True),
    ('catchup="default" catchup-days="0"', True, False),
    ('timeshift="inf"', False, True),
])
def test_m3u_archive_window_handles_unusable_numbers(metadata, supported, in_window):
    client = _client()
    result = main.IPTVClient._parse_m3u_return(
        client, f'#EXTM3U\n#EXTINF:-1 {metadata},Station\nhttps://test.teleelevidenie.com/live.ts\n')
    channel, = result
    assert main.IPTVClient._channel_has_catchup(client, channel) is supported
    now = datetime.datetime.now(datetime.timezone.utc)
    assert main.IPTVClient._within_catchup_window(client, channel, now - datetime.timedelta(days=3)) is in_window


class TestExpandCatchupTemplate:
    def test_template_style_is_detected(self):
        assert main._expand_catchup_template("?utc=${start}&lutc=${timestamp}", START, END) is not None

    def test_plain_path_is_not_a_template(self):
        assert main._expand_catchup_template("/1234", START, END) is None
        assert main._expand_catchup_template("", START, END) is None

    def test_epoch_tokens_render_utc_epochs(self):
        expanded = main._expand_catchup_template("?utc=${start}&lutc=${timestamp}", START, END)
        start_epoch = str(int(START.timestamp()))
        # ${timestamp} renders the real current time; only check its presence.
        assert expanded.startswith(f"?utc={start_epoch}&lutc=")
        assert expanded != f"?utc={start_epoch}&lutc="

    def test_kodi_brace_tokens(self):
        expanded = main._expand_catchup_template("?utc={utc}&lutc={lutc}", START, END)
        assert expanded.startswith(f"?utc={int(START.timestamp())}&lutc=")

    def test_offset_shifts_rendered_instants(self):
        expanded = main._expand_catchup_template("?b={utc}", START, END, offset_hours=2)
        assert expanded == f"?b={int(START.timestamp()) - 7200}"


class TestGenericCatchupUrl:
    @pytest.mark.parametrize("scheme", ["http", "https"])
    @pytest.mark.parametrize("catchup", ["default", "append"])
    def test_absolute_template_uses_archive_url(self, scheme, catchup):
        channel = {
            "url": "https://live.example/1234.ts?token=live|User-Agent=Live",
            "catchup": catchup,
            "catchup-source": f"{scheme}://archive.example/1234?utc={{utc}}&duration={{duration}}",
            "catchup-offset": "2",
            "http-user-agent": "Archive Agent",
        }
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url == (
            f"{scheme}://archive.example/1234?utc={int(START.timestamp()) - 7200}"
            "&duration=3600|User-Agent=Archive%20Agent"
        )

    def test_append_template_uses_channel_url(self):
        client = _client()
        channel = {
            "url": "https://host/live/1234/index.m3u8",
            "catchup": "append",
            "catchup-source": "?utc=${start}&lutc=${timestamp}",
        }
        url = main.IPTVClient._build_generic_catchup_url(client, channel, START, END)
        assert url.startswith("https://host/live/1234/index.m3u8?utc=")
        assert "lutc=" in url
        # The old broken form must not come back.
        assert f"/{int(START.timestamp())}/" not in url

    def test_append_template_keeps_existing_query(self):
        client = _client()
        channel = {
            "url": "https://host/live/1234?token=x",
            "catchup-source": "?utc=${start}",
        }
        url = main.IPTVClient._build_generic_catchup_url(client, channel, START, END)
        assert url == f"https://host/live/1234?token=x&utc={int(START.timestamp())}"

    def test_path_style_still_builds_segments(self):
        client = _client()
        channel = {
            "url": "http://host:8080/live/user/pass/1234.ts",
            "catchup": "default",
            "catchup-source": "http://host:8080",
        }
        url = main.IPTVClient._build_generic_catchup_url(client, channel, START, END)
        # start_token is rendered in the machine's local time; duration is UTC.
        assert url.startswith("http://host:8080/1234/")
        assert url.endswith("/60/")

    def test_url_pipe_modifier_not_duplicated(self):
        client = _client()
        channel = {
            "url": "https://host/live/1234.m3u8|User-Agent=Agent",
            "catchup-source": "?utc=${start}",
            "http-user-agent": "Other",
        }
        url = main.IPTVClient._build_generic_catchup_url(client, channel, START, END)
        assert url.count("|") == 1

    def test_offset_hours_applied(self):
        client = _client()
        channel = {
            "url": "https://host/live/1234",
            "catchup-source": "?utc=${start}",
            "catchup-offset": "2",
        }
        url = main.IPTVClient._build_generic_catchup_url(client, channel, START, END)
        assert url == f"https://host/live/1234?utc={int(START.timestamp()) - 7200}"

    def test_wall_clock_tokens_use_the_channels_timezone(self):
        """A date/hour template was filled from UTC, not the provider's clock.

        A programme at 12:00 UTC on a "date={Y}{m}{d}{H}{M}" archive is
        14:00 in Berlin; the URL asked for 1200 and the provider answered 404.
        """
        channel = {
            "url": "https://host/live/1234",
            "catchup-source": "http://archive.example/x?date={Y}{m}{d}{H}{M}",
            "catchup-timezone": "Europe/Berlin",
        }
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url == "http://archive.example/x?date=202609061400"

    def test_an_inverted_programme_window_is_refused(self):
        """A guide row ending before it starts asked for an impossible window."""
        channel = {"url": "https://host/live/1", "catchup": "xc"}
        with pytest.raises(main.ProviderError):
            main.IPTVClient._resolve_catchup_url(_client(), channel, END, START)


class TestLegacyTimeshiftMetadata:
    def test_teleelevidenie_timeshift_enables_catchup(self):
        client = _client()
        channel = {
            "url": "https://test.teleelevidenie.com/stream.m3u8",
            "timeshift": "3",
        }
        assert main.IPTVClient._channel_has_catchup(client, channel) is True

    def test_teleelevidenie_hls_timeshift_uses_utc_template(self):
        client = _client()
        live_url = "https://test.teleelevidenie.com/stream.m3u8"
        channel = {"url": live_url, "timeshift": "3"}
        url = main.IPTVClient._build_generic_catchup_url(client, channel, START, END)
        assert url.startswith(f"{live_url}?utc={int(START.timestamp())}&lutc=")

    def test_teleelevidenie_ts_uses_the_same_archive_technology(self):
        client = _client()
        live_url = "https://test.teleelevidenie.com/stream.ts"
        channel = {"url": live_url, "timeshift": "3"}
        url = main.IPTVClient._build_generic_catchup_url(client, channel, START, END)
        assert url.startswith(f"{live_url}?utc={int(START.timestamp())}&lutc=")

    def test_timeshift_is_used_as_the_archive_window(self):
        client = _client()
        now = datetime.datetime.now(datetime.timezone.utc)
        channel = {
            "url": "https://test.teleelevidenie.com/stream.m3u8",
            "timeshift": "3",
        }
        assert main.IPTVClient._within_catchup_window(
            client, channel, now - datetime.timedelta(days=2)
        ) is True
        assert main.IPTVClient._within_catchup_window(
            client, channel, now - datetime.timedelta(days=4)
        ) is False

    def test_unknown_provider_is_not_guessed_from_timeshift_alone(self):
        client = _client()
        channel = {"url": "https://unknown.example/live/channel.ts", "timeshift": "3"}
        assert main.IPTVClient._channel_has_catchup(client, channel) is False
        assert main.IPTVClient._build_generic_catchup_url(client, channel, START, END) == ""

    def test_invalid_or_disabled_timeshift_does_not_enable_catchup(self):
        client = _client()
        base = {"url": "https://test.teleelevidenie.com/stream.m3u8"}
        for value in ("", "0", "-1", "invalid", None):
            channel = dict(base, timeshift=value)
            assert main.IPTVClient._channel_has_catchup(client, channel) is False


class TestXtreamCatchupWithoutSource:
    """Xtream/Dispatcharr playlists mark archive channels catchup="xc" only.

    The archive URL is implied by the live URL. Without this the app offered
    catch-up and then failed with "Unable to construct catch-up URL".
    """

    LIVE = "https://tv.example/live/user/pass/90508"

    def test_xc_channel_gets_the_xtream_timeshift_url(self):
        channel = {"url": self.LIVE, "catchup": "xc", "catchup-days": "4",
                   "catchup-timezone": "UTC"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url == "https://tv.example/timeshift/user/pass/60/2026-09-06:12-00/90508.ts"

    def test_short_xtream_path_and_extension(self):
        channel = {"url": "http://host:8080/user/pass/1234.m3u8", "catchup": "xc",
                   "catchup-timezone": "UTC"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url == "http://host:8080/timeshift/user/pass/60/2026-09-06:12-00/1234.ts"

    def test_iana_catchup_timezone_is_honoured(self):
        zoneinfo = pytest.importorskip("zoneinfo")
        try:
            zoneinfo.ZoneInfo("Europe/Berlin")
        except Exception:
            pytest.skip("no time zone database on this machine")
        channel = {"url": self.LIVE, "catchup": "xc", "catchup-timezone": "Europe/Berlin"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert "/2026-09-06:14-00/" in url

    def test_user_agent_rides_along(self):
        channel = {"url": self.LIVE, "catchup": "xc", "catchup-timezone": "UTC",
                   "http-user-agent": "Agent X"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url.endswith(".ts|User-Agent=Agent%20X")

    def test_live_url_header_modifiers_are_kept(self):
        channel = {"url": self.LIVE + ".ts|Referer=https://ref.example/|Cookie=a=b",
                   "catchup": "xc", "catchup-timezone": "UTC", "http-user-agent": "Agent X"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url == ("https://tv.example/timeshift/user/pass/60/2026-09-06:12-00/90508.ts"
                       "|Referer=https://ref.example/|Cookie=a=b|User-Agent=Agent%20X")

    def test_user_agent_in_the_url_tail_is_not_doubled(self):
        channel = {"url": self.LIVE + "|User-Agent=Live", "catchup": "xc",
                   "catchup-timezone": "UTC", "http-user-agent": "Live"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url.endswith(".ts|User-Agent=Live")

    def test_a_ua_alias_in_the_url_tail_counts_as_the_user_agent(self):
        channel = {"url": self.LIVE + "|UA=Live", "catchup": "xc",
                   "catchup-timezone": "UTC", "http-user-agent": "Other"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url.endswith(".ts|UA=Live")

    def test_live_url_query_token_is_kept(self):
        channel = {"url": self.LIVE + ".ts?token=abc|Referer=https://ref.example/",
                   "catchup": "xc", "catchup-timezone": "UTC"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url == ("https://tv.example/timeshift/user/pass/60/2026-09-06:12-00/90508.ts"
                       "?token=abc|Referer=https://ref.example/")

    def test_non_xtream_url_is_not_guessed(self):
        channel = {"url": "https://cdn.example/hls/channel/index.m3u8", "catchup": "xc"}
        assert main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END) == ""

    def test_other_catchup_modes_without_source_still_build_nothing(self):
        channel = {"url": self.LIVE, "catchup": "default"}
        assert main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END) == ""

    def test_catchup_timezone_also_applies_to_path_style_sources(self):
        channel = {"url": "http://host:8080/live/user/pass/1234.ts", "catchup": "default",
                   "catchup-source": "http://host:8080", "catchup-timezone": "UTC"}
        url = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
        assert url == "http://host:8080/1234/2026-09-06:12-00/60/"


class TestPlaylistHeaderCatchupTimezone:
    TEXT = (
        '#EXTM3U x-tvg-url="https://tv.example/xmltv.php" catchup-timezone="UTC"\n'
        '#EXTINF:-1 tvg-id="3012" catchup="xc" catchup-days="4" group-title="USA: News",CNN\n'
        'https://tv.example/live/user/pass/90508\n'
        '#EXTINF:-1 tvg-id="13821" group-title="Canada",CBC\n'
        'https://tv.example/live/user/pass/93802\n'
    )

    def test_header_timezone_reaches_catchup_channels_only(self):
        channels = main.IPTVClient._parse_m3u_return(_client(), self.TEXT)
        assert channels[0]["catchup-timezone"] == "UTC"
        assert "catchup-timezone" not in channels[1]

    def test_header_timezone_marks_every_channel_as_dispatcharr(self):
        """The whole playlist comes from the restreamer, not just its archive
        channels: every channel of it skips the player's buffer cushion."""
        channels = main.IPTVClient._parse_m3u_return(_client(), self.TEXT)
        assert [ch.get("dispatcharr") for ch in channels] == [True, True]
        plain = main.IPTVClient._parse_m3u_return(_client(), '#EXTM3U\n#EXTINF:-1,A\nhttp://a/1\n')
        assert "dispatcharr" not in plain[0]

    def test_parser_version_is_part_of_the_cache_hash(self):
        plain = __import__("hashlib").sha1(self.TEXT.encode("utf-8")).hexdigest()
        assert main.IPTVClient._playlist_text_hash(None, self.TEXT) != plain


def test_radio_hint_does_not_leak_onto_a_bare_url_entry():
    text = (
        "#EXTM3U\n"
        '#EXTINF:-1 radio="true",Radio One\n'
        "http://host/radio1\n"
        "http://host/bare\n"
    )
    channels = main.IPTVClient._parse_m3u_return(_client(), text)
    assert channels[0].get("media_hint") == "audio"
    assert "media_hint" not in channels[1]


@pytest.mark.parametrize("source", ["?utc={utc}&seconds={duration}", "https://tv.example/archive/42", ""])
@pytest.mark.parametrize("offset", ["inf", "-inf", "NaN", "1e100", "-100000000", "garbage"])
def test_invalid_archive_offset_preserves_the_unadjusted_window(source, offset):
    channel = {"url": "https://tv.example/live/user/pass/42.ts", "catchup": "xc",
               "catchup-timezone": "UTC", "catchup-source": source}
    expected = main.IPTVClient._build_generic_catchup_url(_client(), channel, START, END)
    assert expected
    assert main.IPTVClient._build_generic_catchup_url(
        _client(), dict(channel, **{"catchup-offset": offset}), START, END) == expected
    assert main.IPTVClient._build_generic_catchup_url(
        _client(), dict(channel, **{"catchup-offset": "0.5"}), START, END) != expected
