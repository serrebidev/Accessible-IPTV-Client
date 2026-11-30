"""A hand-started EPG import has to say when it has finished.

The import runs for anything from seconds to the better part of an hour on a
worker thread with no window of its own. Before this, ``File > Import EPG to
DB`` said "will start in the background" and then never spoke again, so the
only way to know it had ended was to go looking for new programme data --
useless with a screen reader. The automatic refresh must stay silent, though:
it fires on its own schedule and a box popping up unasked would steal focus.
"""

import os
import sys
import threading
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

C = main.IPTVClient

BOUND = (
    "start_epg_import_background",
    "finish_import_background",
    "_report_epg_import_finished",
    "import_epg",
    "_offer_epg_schema_repair",
    "_hash_epg_sources",
    "_should_auto_import_epg",
    "_get_epg_auto_interval_seconds",
    "_epg_import_interval_elapsed",
    "_refresh_epg_when_due",
)


def _client(monkeypatch, sources=("http://example.invalid/epg.xml",), epg_enabled=True):
    """An IPTVClient stub carrying the real import/notify methods."""
    client = types.SimpleNamespace()
    client.epg_importing = False
    client._epg_import_notify = False
    client.epg_sources = list(sources)
    client.config = {"epg_enabled": epg_enabled}
    client._epg_match_lock = threading.Lock()
    client._epg_match_cache = {}
    client.boxes = []
    client.queued = []
    client.highlighted = []
    client.threads = []
    client.on_highlight = lambda: client.highlighted.append(True)
    client._refresh_now_playing_labels = lambda: None
    client._show_or_queue_message_box = lambda m, c, s: client.queued.append((m, c, s))
    for name in BOUND:
        setattr(client, name, types.MethodType(getattr(C, name), client))

    monkeypatch.setattr(main, "save_config", lambda cfg: None)
    monkeypatch.setattr(main, "message_box",
                        lambda msg, cap, style=0, **kw: client.boxes.append((msg, cap)) or 0)

    class _Thread:
        """Records the worker instead of running it."""

        def __init__(self, target=None, daemon=None, name=None, args=(), kwargs=None):
            self.target = target
            self.args = args

        def start(self):
            client.threads.append(self.target)

    monkeypatch.setattr(main.threading, "Thread", _Thread)
    return client


class TestManualImportReportsCompletion:
    def test_manual_import_arms_the_completion_notice(self, monkeypatch):
        client = _client(monkeypatch)

        client.import_epg(None)

        assert client.epg_importing is True
        assert client._epg_import_notify is True
        assert [cap for _msg, cap in client.boxes] == ["Import Started"]

    def test_finishing_a_manual_import_says_so(self, monkeypatch):
        client = _client(monkeypatch)
        client.import_epg(None)

        client.finish_import_background(True)

        assert client.epg_importing is False
        assert [cap for _msg, cap, _style in client.queued] == ["Import Complete"]
        # The notice does not survive into the next, automatic import.
        assert client._epg_import_notify is False

    def test_a_failed_manual_import_says_that_instead(self, monkeypatch):
        client = _client(monkeypatch)
        client.import_epg(None)

        client.finish_import_background(False)

        assert [cap for _msg, cap, _style in client.queued] == ["Import Failed"]
        # A failure must not be recorded as a successful refresh, or the
        # automatic import would skip its next run.
        assert "epg_last_import_epoch" not in client.config

    def test_the_guide_is_reloaded_before_the_box_appears(self, monkeypatch):
        """The box is modal; the refresh must already be under way behind it."""
        client = _client(monkeypatch)
        client.import_epg(None)
        client.threads.clear()
        order = []
        client.on_highlight = lambda: order.append("highlight")
        client._show_or_queue_message_box = lambda *a: order.append("box")

        client.finish_import_background(True)

        assert order == ["highlight", "box"]


class TestAutomaticImportStaysSilent:
    def test_background_refresh_shows_no_box(self, monkeypatch):
        client = _client(monkeypatch)

        assert client.start_epg_import_background(force=True) is True
        client.finish_import_background(True)

        assert client.queued == []
        assert client.boxes == []


class TestAnImportThatLoadedNothing:
    """A guide that could not be reached is not an up-to-date guide.

    Every source fails on its own and the importer logs it and moves on, so
    the import itself never fails. The run used to report success anyway:
    the box said the guide was up to date, and the run was recorded as a
    fresh import, which suppressed the next automatic one.
    """

    def _run_the_worker(self, monkeypatch, imported):
        client = _client(monkeypatch)

        class _DB:
            def __init__(self, *args, **kwargs):
                pass

            def import_epg_xml(self, sources):
                return imported

            def close(self):
                pass

        monkeypatch.setattr(main, "EPGDatabase", _DB)
        calls = []
        monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: calls.append((fn, a)))

        client.start_epg_import_background(force=True, notify=True)
        client.threads[-1]()  # the import worker

        assert calls, "the worker never reported back"
        assert calls[0][0] == client.finish_import_background
        return client, calls[0][1][0]

    def test_a_run_that_imported_nothing_is_a_failure(self, monkeypatch):
        client, success = self._run_the_worker(monkeypatch, 0)

        assert success is False
        client.finish_import_background(success)
        assert [cap for _msg, cap, _style in client.queued] == ["Import Failed"]
        # A failed run must not be recorded as a fresh import, or the
        # automatic import would skip its next run.
        assert "epg_last_import_epoch" not in client.config

    def test_a_run_that_imported_a_guide_is_a_success(self, monkeypatch):
        _client_, success = self._run_the_worker(monkeypatch, 2)

        assert success is True


class TestImportThatNeverStarts:
    def test_no_sources_warns_and_promises_nothing(self, monkeypatch):
        client = _client(monkeypatch, sources=())

        client.import_epg(None)

        assert [cap for _msg, cap in client.boxes] == ["No Sources"]
        assert client.epg_importing is False
        assert client._epg_import_notify is False

    def test_epg_turned_off_warns_instead_of_promising_a_result(self, monkeypatch):
        """Otherwise "will start in the background" was shown for an import
        that start_epg_import_background silently declined to run."""
        client = _client(monkeypatch, epg_enabled=False)

        client.import_epg(None)

        assert [cap for _msg, cap in client.boxes] == ["EPG Not Available"]
        assert client.epg_importing is False

    def test_a_second_import_is_refused_while_one_runs(self, monkeypatch):
        client = _client(monkeypatch)
        client.import_epg(None)
        client.boxes.clear()

        client.import_epg(None)

        assert [cap for _msg, cap in client.boxes] == ["In Progress"]

    def test_start_reports_whether_it_actually_started(self, monkeypatch):
        client = _client(monkeypatch)
        assert client.start_epg_import_background(force=True, notify=True) is True
        assert client.start_epg_import_background(force=True, notify=True) is False


def test_schema_repair_starts_a_real_import(monkeypatch):
    """Accepting the "database is from an older version" repair must import.

    It used to launch ``self._refresh_epg`` on a thread - a method that has
    never existed on IPTVClient - so saying Yes raised AttributeError and the
    database stayed broken with no sign that anything had gone wrong.
    """
    client = _client(monkeypatch)
    monkeypatch.setattr(main, "message_box",
                        lambda msg, cap, style=0, **kw: client.boxes.append((msg, cap)) or main.wx.YES)

    client._offer_epg_schema_repair()

    assert client.epg_importing is True
    assert client._epg_import_notify is True
    assert client.threads, "no import worker was started"


def test_schema_repair_declined_starts_nothing(monkeypatch):
    client = _client(monkeypatch)
    monkeypatch.setattr(main, "message_box",
                        lambda msg, cap, style=0, **kw: main.wx.NO)

    client._offer_epg_schema_repair()

    assert client.epg_importing is False


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))


class TestSourcesChangedDuringImport:
    """A playlist refresh can discover a guide while an import is running.

    The import requested for it is refused (one is already running), and the
    finishing import used to record the live list as imported, so the new
    guide waited for the next scheduled import, hours later.
    """

    def test_the_imported_list_is_recorded_and_the_new_one_imported_next(self, monkeypatch):
        old = "http://example.invalid/epg.xml"
        client = _client(monkeypatch, sources=(old,))
        later = []
        monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: later.append(fn))

        assert client.start_epg_import_background(force=True) is True
        client.epg_sources = [old, "http://new.invalid/guide.xml"]
        assert client.start_epg_import_background() is False  # refused: one is running

        client.finish_import_background(True)

        assert client.config["epg_last_sources_hash"] == client._hash_epg_sources([old])
        assert later == [client.start_epg_import_background]

    def test_no_follow_up_import_when_nothing_changed(self, monkeypatch):
        client = _client(monkeypatch)
        later = []
        monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *a, **k: later.append(fn))

        client.start_epg_import_background(force=True)
        client.finish_import_background(True)

        assert later == []


def test_a_real_partial_import_keeps_last_full_refresh_and_reports_the_count(tmp_path, monkeypatch):
    from unittest.mock import Mock

    first, second = tmp_path / "first.xml", tmp_path / "offline.xml"
    first.write_text('<tv><channel id="a"><display-name>Alpha</display-name></channel></tv>')
    client = _client(monkeypatch, (str(first), str(second)))
    monkeypatch.setattr(main, "get_db_path", lambda: str(tmp_path / "guide.db"))
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args: fn(*args))
    dvr = Mock()
    client._ensure_dvr_scheduler = lambda **_: dvr
    client.config["epg_last_import_epoch"] = 100
    client.config["epg_last_sources_hash"] = client._hash_epg_sources(client.epg_sources)

    assert client.start_epg_import_background(force=True, notify=True)
    client.threads.pop(0)()
    assert not client.epg_importing
    assert client.config["epg_last_import_epoch"] == 100
    assert client._should_auto_import_epg(client.epg_sources) is False  # avoid immediate re-fetch
    message, caption, style = client.queued[-1]
    assert "1 of 2 sources" in message and "up to date" not in message
    assert caption == "Partial EPG Import" and style & main.wx.ICON_WARNING
    dvr.request_series_scan.assert_called_once()
    assert client._epg_incomplete_attempt
    client._epg_incomplete_attempt = (client._hash_epg_sources(client.epg_sources), 0)
    assert client._should_auto_import_epg(client.epg_sources) is True

    second.write_text('<tv><channel id="b"><display-name>Beta</display-name></channel></tv>')
    assert client.start_epg_import_background(notify=True)
    client.threads.pop()()
    assert client.config["epg_last_import_epoch"] > 100
    assert client._epg_incomplete_attempt is None
    assert client.queued[-1][1] == "Import Complete"


def test_automatic_import_checks_freshness_on_worker_and_skips_cleanly(monkeypatch):
    client = _client(monkeypatch)
    calls = []
    client._should_auto_import_epg = lambda sources: calls.append(sources) or False
    monkeypatch.setattr(main.wx, "CallAfter", lambda callback, *args: callback(*args))

    assert client.start_epg_import_background()
    assert not calls
    assert client.epg_importing
    assert not client.start_epg_import_background()
    client.threads.pop()()

    assert calls == [client.epg_sources]
    assert not client.epg_importing
    assert client._epg_import_sources is None
    assert not client.queued
    assert not client.highlighted


def test_automatic_import_rechecks_new_sources_after_pending_freshness_check(monkeypatch):
    client = _client(monkeypatch)
    original = client.epg_sources.copy()
    replacement = ["http://example.invalid/replacement.xml"]

    def check(sources):
        assert sources == original
        client.epg_sources = replacement
        return True

    def import_db(*args, **kwargs):
        pytest.fail("obsolete sources were passed to the importer")

    client._should_auto_import_epg = check
    monkeypatch.setattr(main, "EPGDatabase", import_db)
    monkeypatch.setattr(main.wx, "CallAfter", lambda callback, *args: callback(*args))

    assert client.start_epg_import_background()
    client.threads.pop(0)()

    assert client.epg_importing
    assert client._epg_import_sources == replacement
    assert len(client.threads) == 1


@pytest.mark.parametrize("mode", ["interval", "retry", "startup-only", "disabled", "playlist-loading"])
def test_minute_timer_refreshes_due_guide_even_in_tray(monkeypatch, mode):
    client = _client(monkeypatch)
    client.IsShown = lambda: False
    client._epg_autostart_timer = None
    now = 100000
    monotonic = 1000
    monkeypatch.setattr(main.time, "time", lambda: now)
    monkeypatch.setattr(main.time, "monotonic", lambda: monotonic)
    client.config.update(epg_last_import_epoch=now, epg_auto_import_interval_hours=6,
                         epg_last_sources_hash=client._hash_epg_sources(client.epg_sources))
    if mode == "retry":
        client._epg_incomplete_attempt = (client.config["epg_last_sources_hash"], monotonic + 300)
    if mode == "startup-only":
        client.config["epg_auto_import_interval_hours"] = 0
    if mode == "disabled":
        client.config["epg_enabled"] = False
    if mode == "playlist-loading":
        client._playlist_loading = True

    main.IPTVClient._on_now_playing_timer(client, None)
    assert not client.threads
    now += 300 if mode == "retry" else 6 * 3600
    monotonic += 300
    main.IPTVClient._on_now_playing_timer(client, None)
    assert len(client.threads) == (1 if mode in {"interval", "retry"} else 0)
    main.IPTVClient._on_now_playing_timer(client, None)
    assert len(client.threads) == (1 if mode in {"interval", "retry"} else 0)


@pytest.mark.parametrize("value", ["NaN", "inf", "-inf", 1e308])
def test_invalid_automatic_guide_interval_uses_the_default(monkeypatch, value):
    client = _client(monkeypatch)
    client.config["epg_auto_import_interval_hours"] = value
    assert client._get_epg_auto_interval_seconds() == 6 * 3600
