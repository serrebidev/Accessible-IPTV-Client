"""Two scheduled recordings back to back on an account with one connection."""
import time
from types import SimpleNamespace

import pytest

import catchup_direct
import dvr
import recording_limits
import recording_outcome
from client_recording import RecordingReportsMixin

KEY = "one-stream"


def job(name, start, stop, pre=0, post=0):
    return {"id": name, "status": dvr.STATUS_RECORDING, "start_ts": start, "stop_ts": stop,
            "pre_padding_minutes": pre, "post_padding_minutes": post}


def setup(monkeypatch, earlier, *, exclusive=True, config=None):
    monkeypatch.setattr(catchup_direct, "settle_media_session", lambda: None)
    process = SimpleNamespace(code=None)
    process.poll = lambda: process.code
    rec = SimpleNamespace(id=1, connection_key=KEY if exclusive else "", process=process,
                          metadata={"dvr_job_id": earlier["id"], "recording_account": "account"})
    stopped = []
    jobs = {earlier["id"]: earlier}

    def stop(job_id):
        stopped.append(job_id)
        process.code = 0

    client = SimpleNamespace(
        config=config or {},
        dvr_scheduler=SimpleNamespace(get_job=jobs.get, stop_for_handover=stop),
        recorder=SimpleNamespace(
            list_active=lambda: [rec] if process.code is None else [],
            has_active_connection=lambda key: key == KEY and process.code is None))

    def hand_over(following, key=KEY):
        jobs.setdefault(following["id"], following)
        return RecordingReportsMixin._hand_over_recording(client, following, {}, key)

    return hand_over, rec, stopped, jobs


def test_closing_padding_gives_way_to_the_next_programme(monkeypatch):
    now = time.time()
    hand_over, rec, stopped, _jobs = setup(monkeypatch, job("a", now - 3600, now + 300, post=5))
    assert hand_over(job("b", now, now + 3600))
    assert stopped == ["a"]
    assert rec.metadata["handed_over_at"] == pytest.approx(now)


def test_opening_padding_waits_for_the_earlier_programme_to_end(monkeypatch):
    now = time.time()
    hand_over, _rec, stopped, _jobs = setup(monkeypatch, job("a", now - 3600, now + 0.3))
    assert hand_over(job("b", now - 119, now + 3600, pre=2))
    assert stopped == ["a"] and time.time() >= now + 0.3


def test_a_programme_still_running_is_never_cut(monkeypatch):
    now = time.time()
    hand_over, _rec, stopped, _jobs = setup(monkeypatch, job("a", now - 3600, now + 1800, post=5))
    assert not hand_over(job("b", now, now + 3600))
    assert not stopped


def test_a_recording_canceled_while_waiting_stops_nothing(monkeypatch):
    now = time.time()
    hand_over, _rec, stopped, jobs = setup(monkeypatch, job("a", now - 3600, now + 300, post=5))
    jobs["b"] = dict(job("b", now, now + 3600), status=dvr.STATUS_CANCELED)
    assert not hand_over(job("b", now, now + 3600))
    assert not stopped


def test_only_a_full_account_limit_ends_padding(monkeypatch):
    now = time.time()
    monkeypatch.setattr(recording_limits, "channel_key", lambda channel, config: "account")
    monkeypatch.setattr(recording_limits, "normalize", lambda value: value or {})
    for limit, expected in ((1, ["a"]), (2, [])):
        hand_over, _rec, stopped, _jobs = setup(
            monkeypatch, job("a", now - 3600, now + 300, post=5), exclusive=False,
            config={"recording_connection_limits": {"account": limit}})
        hand_over(job("b", now, now + 3600), key="")
        assert stopped == expected


def test_padding_given_up_does_not_make_a_recording_partial(monkeypatch):
    seen = []
    monkeypatch.setattr(recording_outcome, "classify", lambda rec, rc, **kw: seen.append(kw) or "completed")
    client = SimpleNamespace(
        _suppress_recording_notifications=True,
        _ensure_dvr_scheduler=lambda start: SimpleNamespace(
            get_job=lambda job_id: {"start_ts": 1000, "stop_ts": 5000}, mark_finished=lambda *a, **kw: None))
    for extra, expected in (({}, (4000, 1000)), ({"handed_over_at": 4700}, (3700, 1000)),
                            ({"took_over_at": 1120}, (3880, 1120))):
        rec = SimpleNamespace(metadata={"dvr_job_id": "a", **extra}, stderr_tail=[], out_path="missing")
        RecordingReportsMixin._on_recording_finished(client, rec, 0)
        assert (seen[-1]["planned_seconds"], seen[-1]["scheduled_start"]) == expected
