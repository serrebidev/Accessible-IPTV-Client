"""Tests for the "shut down when recording is finished" decision (power.py).

Powering a machine off is not undoable, so the interesting cases here are all the
ones where it must NOT happen: nothing has recorded yet, a capture is still running,
or a scheduled job is still waiting its turn.
"""

import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import power  # noqa: E402


@pytest.mark.parametrize("work", ["active", "scheduled", "preparing", "during-save", "idle"])
def test_countdown_rechecks_recordings_before_requesting_shutdown(monkeypatch, work):
    import main

    active, jobs, requests = [], [], []
    frame = SimpleNamespace(
        _shutdown_after_recordings=True, _recorded_since_shutdown_armed=True, _shutdown_dialog=object(),
        recorder=SimpleNamespace(has_unsettled_recordings=lambda: bool(active)),
        dvr_scheduler=SimpleNamespace(list_jobs=lambda **kwargs: jobs),
        Close=lambda _: None,
    )
    frame._destroy_shutdown_dialog = lambda: setattr(frame, "_shutdown_dialog", None)

    def set_shutdown(armed):
        frame._shutdown_after_recordings = armed
        frame._recorded_since_shutdown_armed = bool(active or jobs) if armed else False
        if work == "during-save" and not armed:
            active.append(object())
        return True

    frame._set_shutdown_after_recordings = set_shutdown
    monkeypatch.setattr(power, "shutdown_computer", lambda: requests.append("shutdown"))
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args: fn(*args))
    if work == "active":
        active.append(object())
    elif work == "scheduled":
        jobs.append({"status": "scheduled"})
    elif work == "preparing":
        frame._pending_catchup_probes = {"episode"}

    main.IPTVClient._shutdown_computer_now(frame)

    assert frame._shutdown_dialog is None
    if work == "idle":
        assert requests == ["shutdown"]
        assert frame._shutdown_after_recordings is False
    else:
        assert requests == []
        assert frame._shutdown_after_recordings is True
        assert frame._recorded_since_shutdown_armed is True



@pytest.mark.parametrize("operation", ["arm", "cancel", "expiry"])
def test_failed_shutdown_setting_save_leaves_session_disarmed(tmp_path, monkeypatch, operation):
    import json
    from unittest.mock import Mock

    import main
    import options

    stored = operation != "arm"
    config_path = tmp_path / "iptvclient.conf"
    config_path.write_text(json.dumps({"shutdown_after_recordings": stored}))
    frame = SimpleNamespace(
        config={"shutdown_after_recordings": stored},
        _shutdown_after_recordings=stored, _recorded_since_shutdown_armed=stored,
        _shutdown_after_item=Mock(), _shutdown_dialog=object() if stored else None,
        recorder=SimpleNamespace(has_unsettled_recordings=lambda: False), Close=Mock(),
    )
    frame._destroy_shutdown_dialog = lambda: setattr(frame, "_shutdown_dialog", None)
    frame._set_shutdown_after_recordings = lambda enabled: main.IPTVClient._set_shutdown_after_recordings(frame, enabled)
    warn = Mock()
    shutdown = Mock()
    monkeypatch.setattr(main, "message_box", warn)
    monkeypatch.setattr(main, "save_config", options.save_config)
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(config_path))
    monkeypatch.setattr(options, "_log_error", Mock())
    monkeypatch.setattr(options.os, "replace", Mock(side_effect=PermissionError("read-only storage")))
    monkeypatch.setattr(power, "shutdown_computer", shutdown)
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args: fn(*args))

    if operation == "arm":
        assert frame._set_shutdown_after_recordings(True) is False
    elif operation == "cancel":
        main.IPTVClient._cancel_pending_shutdown(frame)
    else:
        main.IPTVClient._shutdown_computer_now(frame)

    assert not frame._shutdown_after_recordings
    assert not frame._recorded_since_shutdown_armed
    assert not frame.config["shutdown_after_recordings"]
    assert frame._shutdown_dialog is None
    frame._shutdown_after_item.Check.assert_called_once_with(False)
    shutdown.assert_not_called()
    warn.assert_called_once()
    assert "could not be saved" in warn.call_args.args[0]
    assert json.loads(config_path.read_text()) == {"shutdown_after_recordings": stored}



def test_countdown_restarts_only_after_new_recording_work_finishes(monkeypatch):
    import main

    active, shutdowns, countdowns = [], [], []
    frame = SimpleNamespace(
        _shutdown_after_recordings=True, _recorded_since_shutdown_armed=True, _shutdown_dialog=object(),
        recorder=SimpleNamespace(has_unsettled_recordings=lambda: bool(active)),
    )

    def begin_countdown():
        frame._shutdown_dialog = object()
        countdowns.append(frame._shutdown_dialog)

    frame._begin_shutdown_countdown = begin_countdown
    frame._destroy_shutdown_dialog = lambda: setattr(frame, "_shutdown_dialog", None)
    frame._maybe_shutdown_after_recordings = lambda: main.IPTVClient._maybe_shutdown_after_recordings(frame)
    monkeypatch.setattr(power, "shutdown_computer", lambda: shutdowns.append(True))
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args: fn(*args))

    active.append(object())
    main.IPTVClient._note_recording_started(frame)

    assert frame._shutdown_dialog is None
    main.IPTVClient._shutdown_computer_now(frame)
    frame._maybe_shutdown_after_recordings()
    assert shutdowns == countdowns == []

    active.clear()
    frame._maybe_shutdown_after_recordings()
    frame._maybe_shutdown_after_recordings()
    assert countdowns == [frame._shutdown_dialog]
    assert frame._shutdown_dialog is not None


@pytest.mark.parametrize("stage", ["timer", "probe", "probe-error"])
def test_shutdown_waits_for_the_archive_retry_and_resumes_when_it_ends(monkeypatch, stage):
    from unittest.mock import Mock

    import main

    scheduled = []
    timer = Mock()
    frame = SimpleNamespace(
        _shutdown_after_recordings=True, _recorded_since_shutdown_armed=True, _shutdown_dialog=object(),
        recorder=SimpleNamespace(has_unsettled_recordings=lambda: False, stop=Mock()),
        _catchup_retry_state={}, _catchup_retry_timers={}, _catchup_downloads={},
        _begin_shutdown_countdown=Mock(), _close_catchup_dialog=Mock(),
    )
    frame._destroy_shutdown_dialog = lambda: setattr(frame, "_shutdown_dialog", None)
    frame._maybe_shutdown_after_recordings = lambda: main.IPTVClient._maybe_shutdown_after_recordings(frame)
    frame._set_shutdown_after_recordings = Mock()
    shutdown = Mock()
    monkeypatch.setattr(power, "shutdown_computer", shutdown)
    monkeypatch.setattr(main.wx, "CallAfter", lambda fn, *args: fn(*args))
    monkeypatch.setattr(main, "_schedule_retry", lambda fn, _delay: scheduled.append(fn) or timer)
    report_failure = Mock()
    monkeypatch.setattr(main.IPTVClient, "_report_catchup_preparation_error", report_failure)
    rec = SimpleNamespace(
        id=7, key="catchup:test", stderr_tail=["Server returned 403 Forbidden"],
        stopped_by_user=False, metadata={}, url="https://example.invalid", title="Example",
    )

    def expire_during_probe(*args, **kwargs):
        assert not frame._catchup_retry_timers
        main.IPTVClient._shutdown_computer_now(frame)
        if stage == "probe-error":
            raise OSError("archive source could not be opened")

    frame._begin_catchup_download = expire_during_probe
    assert main.IPTVClient._maybe_retry_catchup_download(
        frame, rec, 1, channel={}, show={}, duration=60, fmt="provider_mkv")

    if stage == "timer":
        main.IPTVClient._shutdown_computer_now(frame)
    else:
        scheduled[0]()

    shutdown.assert_not_called()
    frame._set_shutdown_after_recordings.assert_not_called()
    assert frame._shutdown_dialog is None

    if stage != "probe-error":
        frame._begin_shutdown_countdown.assert_not_called()
        main.IPTVClient._cancel_catchup_download(frame, rec.id)
        report_failure.assert_not_called()
    else:
        report_failure.assert_called_once()

    timer.cancel.assert_called_once()
    assert not frame._catchup_retry_state
    frame._begin_shutdown_countdown.assert_called_once()


class TestShouldShutdown:
    def test_shuts_down_once_everything_has_finished(self):
        assert power.should_shutdown(
            armed=True, recorded_something=True, active_recordings=0, pending_jobs=0) is True

    def test_not_armed(self):
        assert power.should_shutdown(
            armed=False, recorded_something=True, active_recordings=0, pending_jobs=0) is False

    def test_nothing_has_recorded_yet(self):
        # Arming the option on an idle machine must not power it off immediately.
        assert power.should_shutdown(
            armed=True, recorded_something=False, active_recordings=0, pending_jobs=0) is False

    def test_a_recording_is_still_running(self):
        assert power.should_shutdown(
            armed=True, recorded_something=True, active_recordings=1, pending_jobs=0) is False

    def test_a_scheduled_recording_is_still_waiting(self):
        assert power.should_shutdown(
            armed=True, recorded_something=True, active_recordings=0, pending_jobs=1) is False


class TestPendingJobCount:
    def test_counts_only_unfinished_jobs(self):
        jobs = [
            {"status": "scheduled"},
            {"status": "recording"},
            {"status": "stopping"},
            {"status": "completed"},
            {"status": "failed"},
            {"status": "missed"},
            {"status": "canceled"},
        ]
        assert power.pending_job_count(jobs) == 3

    def test_statuses_match_the_dvr_module(self):
        import dvr

        assert power.PENDING_JOB_STATUSES == dvr.ACTIVE_STATUSES

    def test_junk_is_ignored(self):
        assert power.pending_job_count(None) == 0
        assert power.pending_job_count([]) == 0
        assert power.pending_job_count(["not a job", {}, {"status": None}]) == 0


class TestShutdownCommands:
    def test_windows(self):
        # The absolute path: Windows resolves the current directory before
        # System32, so a "shutdown.exe" next to the app would be executed
        # instead - with the user's privileges, while the machine powers off.
        # The Windows directory is not always C:\, so it comes from the
        # environment.
        expected = os.path.join(os.environ.get("SYSTEMROOT", r"C:\Windows"),
                                "System32", "shutdown.exe")
        assert power.shutdown_commands("Windows") == [
            [expected, "/s", "/t", "0"]]

    def test_windows_does_not_force_apps_closed(self):
        # /f would kill whatever else the user left open without letting it save.
        assert "/f" not in power.shutdown_commands("Windows")[0]

    def test_linux_falls_back_from_systemctl(self):
        cmds = power.shutdown_commands("Linux")
        assert cmds[0][0] == "systemctl"
        assert cmds[-1][:2] == ["shutdown", "-h"]

    def test_macos(self):
        assert power.shutdown_commands("Darwin")[0][0] == "osascript"

    def test_unknown_platform_gets_the_posix_commands(self):
        assert power.shutdown_commands("Plan9") == power.shutdown_commands("Linux")


class TestShutdownComputer:
    def test_returns_the_command_that_worked(self):
        calls = []
        used = power.shutdown_computer(system="Windows", runner=calls.append)
        expected = os.path.join(os.environ.get("SYSTEMROOT", r"C:\Windows"),
                                "System32", "shutdown.exe")
        assert calls == [[expected, "/s", "/t", "0"]]
        assert used == [expected, "/s", "/t", "0"]

    def test_falls_through_to_the_next_candidate(self):
        calls = []

        def runner(cmd):
            calls.append(cmd)
            if cmd[0] == "systemctl":
                raise RuntimeError("no systemd here")

        used = power.shutdown_computer(system="Linux", runner=runner)
        assert used[0] == "shutdown"
        assert len(calls) == 2

    def test_every_failure_is_reported_to_the_caller(self):
        def runner(cmd):
            raise RuntimeError("access denied")

        with pytest.raises(RuntimeError) as err:
            power.shutdown_computer(system="Windows", runner=runner)
        # The user has to be told why nothing happened.
        assert "access denied" in str(err.value)


def test_the_shutdown_command_uses_the_windows_system_root(monkeypatch, tmp_path):
    """Windows is not always installed on C:.

    The command is an absolute path so a shutdown.exe sitting next to the app
    is never executed instead, but a hard-coded C: broke on a machine whose
    Windows lives on another drive.
    """
    root = tmp_path / "Windows"
    monkeypatch.setenv("SYSTEMROOT", str(root))
    monkeypatch.setenv("SystemRoot", str(root))

    cmd = power.shutdown_commands("Windows")[0]

    assert cmd[0] == os.path.join(str(root), "System32", "shutdown.exe")
    assert cmd[1:] == ["/s", "/t", "0"]
