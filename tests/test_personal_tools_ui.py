"""Real native controls, worker lifetime guards and seek/bookmark integration."""
import copy
import time
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import wx
import dvr
import favorite_collections
import internal_player
import media_navigation
from media_navigation_ui import MediaNavigationMixin
import options
import personal_tools_ui as ui
import planning_ui
import programme_reminders
import recorder
import saved_searches
import subtitle_cues
from subtitle_pipeline import TimedTextSource, PlaybackPosition

CHANNEL = {"name": "Test", "tvg-id": "test", "playlist-id": "source", "url": "https://example.invalid"}


@pytest.fixture
def owner(tmp_path, monkeypatch):
    app = wx.GetApp() or wx.App(False)
    class Owner(ui.PersonalToolsMixin, wx.Frame):
        def _selected_channel(self):
            return CHANNEL
    frame = Owner(None)
    frame.config = {"playlists": [], "epgs": [], "favorites": ["unchanged"]}
    frame.all_channels = [CHANNEL]
    monkeypatch.setattr(options, "load_config", lambda: copy.deepcopy(frame.config))
    monkeypatch.setattr(options, "get_config_write_target", lambda: str(tmp_path / "config.json"))
    monkeypatch.setattr(ui.full_backup, "paths", lambda: {"search_seen": str(tmp_path / "seen.json")})
    frame.Show()
    app.Yield()
    yield frame
    frame._stop_saved_searches()
    frame.Destroy()
    app.Yield()


def test_favourite_dialog_preserves_default_and_order(owner, monkeypatch):
    dialog = ui.FavouriteListsDialog(owner)
    try:
        monkeypatch.setattr(ui, "text_entry", lambda *a: "Esti tévé")
        dialog._new(None)
        dialog._add(None)
        assert dialog.entries.GetString(0) == "Test"
        assert owner.config["favorites"] == ["unchanged"]
        assert dialog.entries.GetName() == "Channels"
        assert dialog.lists.GetName() == "Favourite Lists"
        monkeypatch.setattr(ui, "confirm", lambda *a: True)
        dialog._remove(None)
        assert dialog.entries.GetCount() == 0
        assert owner.config["favorites"] == ["unchanged"]
    finally:
        dialog.Destroy()


def test_failed_config_write_keeps_favourites_in_memory(owner, monkeypatch):
    def fail(config):
        raise OSError("disk full")
    monkeypatch.setattr(options, "_save_config_locked", fail)
    with pytest.raises(OSError):
        owner._save_tool_setting("favorite_collections", lambda value: favorite_collections.create([], "A")[0])
    assert "favorite_collections" not in owner.config


def test_running_recording_start_is_readonly_and_preserves_seconds(owner):
    now = time.time()
    job = {"title": "Title", "status": "recording", "start_ts": now-60.125, "stop_ts": now+600}
    dialog = ui.RecordingTimesDialog(owner, CHANNEL, job)
    try:
        assert not dialog.start.IsEditable() and dialog.end.IsEditable()
        ended = []
        dialog.EndModal = ended.append
        dialog._accept(None)
        assert ended == [wx.ID_OK]
        assert dialog.values[1] == job["start_ts"]
        assert dialog.end.GetName().startswith("End")
    finally:
        dialog.Destroy()


def test_search_editor_keeps_scope_and_has_named_native_controls(owner):
    rule = saved_searches.new_rule("híradó", channels=["a"*64], description=True)
    dialog = ui.SearchRuleDialog(owner, owner, rule)
    try:
        dialog.EndModal = lambda code: None
        dialog.query.SetValue("koncert")
        dialog._accept(None)
        assert dialog.value["id"] == rule["id"]
        assert dialog.value["channels"] == rule["channels"]
        assert dialog.value["description"] is True
        assert dialog.scope.GetName() == "Channels"
    finally:
        dialog.Destroy()


@pytest.mark.parametrize("recording", [True, False])
def test_search_result_action_uses_the_exact_favourite_variant(owner, recording):
    alternative = dict(CHANNEL, url="https://example.invalid/alternative")
    owner.all_channels = [alternative, CHANNEL]
    entry = favorite_collections.selected_entry(CHANNEL, owner.all_channels)
    owner.config["favorite_collections"] = [{"id": "a" * 32, "name": "TV", "entries": [entry]}]
    rule_dialog = ui.SearchRuleDialog(owner, owner)
    try:
        rule_dialog.query.SetValue("Hírek")
        rule_dialog.scope.SetSelection(rule_dialog.scope.GetItems().index("TV"))
        rule_dialog.EndModal = lambda code: None
        rule_dialog._accept(None)
        rule = rule_dialog.value
        assert rule["channels"] == [entry["key"]]
    finally:
        rule_dialog.Destroy()

    owner.config["saved_programme_searches"] = [rule]
    match = {"id": "one", "title": "Hírek", "start": "20301210190000", "channel": "Test",
             "description": "", "channel_keys": [entry["key"]], "channel_entries": [entry]}
    owner._saved_search_results = [{"rule": rule["id"], "matches": [match]}]
    calls = []
    callback = "_schedule_program_recording" if recording else "_set_programme_reminder"
    setattr(owner, callback, lambda channel, programme: calls.append((channel, programme)))
    dialog = ui.SavedSearchesDialog(owner)
    try:
        dialog._action(recording)
        deadline = time.monotonic() + 2
        while dialog.resolving and time.monotonic() < deadline:
            wx.GetApp().Yield()
            time.sleep(0.002)
        assert calls == [(CHANNEL, match)]
    finally:
        dialog.closed = True
        dialog.Destroy()


def test_closed_dialog_does_not_receive_worker_result(owner, monkeypatch):
    rows, key = favorite_collections.create([], "A")
    owner.config["favorite_collections"] = favorite_collections.edit(rows, key, add=CHANNEL)
    queued, threads = [], []
    monkeypatch.setattr(ui.wx, "CallAfter", lambda callback, *args: queued.append((callback,args)))
    monkeypatch.setattr(ui.threading, "Thread", lambda **kw: SimpleNamespace(start=lambda: threads.append(kw["target"])))
    dialog = ui.FavouriteListsDialog(owner)
    dialog._play(None)
    dialog.closed = True
    dialog.Destroy()
    threads[0]()
    callback, args = queued.pop()
    callback(*args)  # must never address a destroyed native control


def test_saved_search_completion_from_replaced_playlist_is_discarded(owner, monkeypatch):
    owner.config["saved_programme_searches"] = [saved_searches.new_rule("news")]
    queued, workers, committed = [], [], []
    monkeypatch.setattr(ui.wx, "CallAfter", lambda callback, *args: queued.append((callback,args)))
    monkeypatch.setattr(ui.threading, "Thread", lambda **kw: SimpleNamespace(start=lambda: workers.append(kw["target"])))
    monkeypatch.setattr(saved_searches, "scan", lambda *a, **kw: [{"rule":"old","matches":[]}])
    monkeypatch.setattr(saved_searches, "commit_seen", lambda *a, **kw: (committed.append(a), ({}, 0))[1])
    owner._scan_saved_searches()
    owner.all_channels = [dict(CHANNEL)]
    workers[0]()
    callback, args = queued.pop(0)
    callback(*args)
    assert not committed and not getattr(owner, "_saved_search_results", [])
    assert queued  # a new scan is queued for the replacement playlist


@pytest.mark.parametrize("request_after_worker", [False, True])
def test_saved_search_refresh_preserves_the_pending_notification(owner, tmp_path, monkeypatch, request_after_worker):
    class Worker:
        def __init__(self, target, **kwargs):
            self.run = target
            self.alive = False

        def start(self):
            self.alive = True
            workers.append(self)

        def is_alive(self):
            return self.alive

        def finish(self):
            self.run()
            self.alive = False

    owner.config["saved_programme_searches"] = [saved_searches.new_rule("news")]
    queued, workers, statuses, speech = [], [], [], []
    result = [{"matches": [{"id": "a" * 64, "end_ts": time.time() + 7200}]}]
    monkeypatch.setattr(ui.threading, "Thread", Worker)
    monkeypatch.setattr(ui.wx, "CallAfter", lambda callback, *args: queued.append((callback, args)))
    monkeypatch.setattr(saved_searches, "scan", lambda *args, **kwargs: result)
    owner._tool_status = statuses.append
    owner._speak = lambda text, category: speech.append((text, category))

    owner._scan_saved_searches()
    if request_after_worker:
        workers[0].finish()
    owner._scan_saved_searches()
    owner._scan_saved_searches()
    assert len(workers) == 1
    if not request_after_worker:
        workers[0].finish()
    assert "a" * 64 in saved_searches.read_seen(tmp_path / "seen.json")

    callback, args = queued.pop(0)
    callback(*args)
    assert owner._saved_search_results == result
    assert statuses == [ui._("New programme matches: {count}.").format(count=1)]
    assert speech == [(statuses[0], "guide")]

    callback, args = queued.pop(0)
    callback(*args)
    assert len(workers) == 2
    workers[1].finish()
    callback, args = queued.pop(0)
    callback(*args)
    assert not queued and len(speech) == 1


class NavigationHarness(MediaNavigationMixin):
    def __init__(self):
        self.position, self.length = 30000, 120000
        self._vlc_generation = 1
        self._current_stream_kind = "vod"
        self.sent, self.messages, self.saves = [], [], []
        self.player = SimpleNamespace(get_time=lambda: self.position, get_length=lambda: self.length,
                                      is_seekable=lambda: True, set_time=self.sent.append)
    def _navigation_message(self, text):
        self.messages.append(text)
    def _save_resume_checkpoint(self, force=False):
        self.saves.append(self.position)


def test_seek_waits_for_actual_clock_and_combines_repeated_shortcuts():
    frame = NavigationHarness()
    frame._seek_media(delta=10000)
    frame._seek_media(delta=10000)
    assert frame.sent == [40000, 50000]
    assert frame._poll_media_seek() and not frame.saves
    frame.position = 50000
    assert not frame._poll_media_seek()
    assert frame.saves == [50000]
    assert "00:00:50" in frame.messages[-1] and "00:01:10" in frame.messages[-1]


def test_small_seek_waits_for_the_clock_to_move_toward_the_target():
    frame = NavigationHarness()
    frame.position = 30600
    frame._seek_media(target=30000)
    for position in (30600, 30500, 30700, -1):
        frame.position = position
        assert frame._poll_media_seek()
        assert not frame.messages and not frame.saves
    frame.position = 30050
    assert not frame._poll_media_seek()
    assert frame.saves == [30050]


def test_seek_never_affects_live_or_stale_session():
    frame = NavigationHarness()
    frame._current_stream_kind = "live"
    frame._seek_media(delta=10000)
    assert not frame.sent
    frame._current_stream_kind = "vod"
    frame._seek_media(delta=10000)
    frame._vlc_generation += 1
    frame.position = 40000
    assert not frame._poll_media_seek() and not frame.saves


def test_pending_seek_cannot_overwrite_existing_resume_bookmark():
    frame = SimpleNamespace(_pending_media_seek=media_navigation.PendingSeek(1, 60000, time.monotonic(), 10000),
                            _vlc_generation=1)
    internal_player.InternalPlayerFrame._save_resume_checkpoint(frame, force=True)
    # No _resume_config or player is needed: pending validation returns before
    # even looking at the old media clock.


def test_explicit_seek_invalidates_subtitle_timeline_without_rebuilding_index():
    source = TimedTextSource([subtitle_cues.Cue(0, 5000, "first"), subtitle_cues.Cue(10000, 15000, "second")])
    before = source.sample(PlaybackPosition(2000), source="test")
    index = source._index
    source.seeked()
    after = source.sample(PlaybackPosition(12000), source="test")
    assert after.snapshot.generation > before.snapshot.generation
    assert after.snapshot.text == "second" and source._index is index


def test_manual_edit_dispatches_only_one_pending_or_running_job(owner):
    # Use the actual scheduled-recordings control and handler, not a source assertion.
    import main
    job = {"id":"a", "status":"recording", "title":"Test", "channel_name":"Test", "format":"mkv"}
    calls = []
    owner._schedule_window_label = lambda row: "20:00"
    owner._recording_format_label = str
    owner._schedule_by_time = lambda **kw: calls.append(kw)
    sched = SimpleNamespace(list_jobs=lambda **kw: [job])
    dialog = main.ScheduledRecordingsDialog(owner, sched)
    try:
        dialog._edit_times()
        assert calls[0]["job"] == job and calls[0]["job"] is not job
    finally:
        dialog.Destroy()


def _wait_for_restore(predicate):
    deadline = time.monotonic() + 5
    while not predicate() and time.monotonic() < deadline:
        wx.GetApp().Yield()
        time.sleep(0.002)
    assert predicate()


@pytest.mark.parametrize("outcome", ["play", "stop", "new-playback", "reload", "shutdown", "ambiguous", "error"])
def test_reminder_channel_lookup_runs_off_wx_and_ignores_stale_results(owner, monkeypatch, outcome):
    from main import IPTVClient

    entered, release, heartbeat = Event(), Event(), Event()
    original = programme_reminders.resolve_channel

    def slow_lookup(row, channels, *, canceled):
        assert not wx.IsMainThread()
        entered.set()
        assert release.wait(5)
        if outcome == "error":
            raise OSError("lookup failed")
        return original(row, channels, canceled=canceled)

    monkeypatch.setattr(programme_reminders, "resolve_channel", slow_lookup)
    if outcome == "ambiguous":
        owner.all_channels.append(dict(CHANNEL, url="https://example.invalid/another"))
    owner._reminders_stopped = False
    owner._play_live_channel = Mock()
    owner._show_or_queue_message_box = Mock()
    owner._reminder_failed = Mock()
    row = {"channel_key": programme_reminders.station_key(CHANNEL)}
    planning_ui.PlanningMixin._play_reminder_channel(owner, row)
    worker = owner._reminder_playback_worker
    try:
        _wait_for_restore(entered.is_set)
        wx.CallAfter(heartbeat.set)
        _wait_for_restore(heartbeat.is_set)
        owner._play_live_channel.assert_not_called()

        if outcome == "stop":
            IPTVClient._cancel_pending_portal_playback(owner)
        elif outcome == "new-playback":
            newer = owner._playback_request = object()
        elif outcome == "reload":
            owner.all_channels = []
        elif outcome == "shutdown":
            planning_ui.PlanningMixin._stop_reminders(owner)

        release.set()
        _wait_for_restore(lambda: worker.running == 0 and owner._reminder_playback_request is None)
        if outcome == "new-playback":
            assert owner._playback_request is newer
        else:
            assert owner._playback_request is None

        if outcome == "play":
            owner._play_live_channel.assert_called_once_with(CHANNEL)
        else:
            owner._play_live_channel.assert_not_called()
        if outcome == "ambiguous":
            owner._show_or_queue_message_box.assert_called_once()
            assert owner._show_or_queue_message_box.call_args.args[0] == "Channel Not Found"
        else:
            owner._show_or_queue_message_box.assert_not_called()
        if outcome == "error":
            owner._reminder_failed.assert_called_once()
            assert str(owner._reminder_failed.call_args.args[0]) == "lookup failed"
        else:
            owner._reminder_failed.assert_not_called()
    finally:
        release.set()
        worker.close()


@pytest.mark.parametrize("phase", ["finalizing", "completion", "admission", "retry", "late-start", "idle"])
def test_backup_restore_checks_recording_work_before_stopping_services(owner, tmp_path, monkeypatch, phase):
    manager = owner.recorder = recorder.RecordingManager()
    scheduler = Mock()
    scheduler.list_jobs.return_value = []
    owner._ensure_dvr_scheduler = lambda: scheduler
    owner._start_reminders = Mock()
    owner._start_saved_searches = Mock()
    owner._stop_reminders = Mock()
    owner.Close = Mock()
    stage = Mock()
    error = Mock()
    monkeypatch.setattr(ui.full_backup, "stage_restore", stage)
    monkeypatch.setattr(ui, "error_box", error)
    monkeypatch.setattr(ui, "confirm", lambda *_: True)
    if phase == "finalizing":
        manager._recordings[1] = SimpleNamespace(process=SimpleNamespace(poll=lambda: 0))
    elif phase == "completion":
        manager._watchers.add(object())
    elif phase == "admission":
        owner._recording_start_lanes = {"one": Event()}
    elif phase == "retry":
        owner._catchup_retry_state = {"one": 1}
    elif phase == "late-start":
        def finish_stop(**_kwargs):
            with manager._lock:
                manager._starting.add(object())
            return True
        scheduler.stop.side_effect = finish_stop

    backup = {"config": {"playlists": [], "epgs": []}}
    owner._backup_import_ready(backup, None)

    if phase == "idle":
        _wait_for_restore(lambda: owner.Close.called)
        scheduler.stop.assert_called_once_with(wait=True)
        stage.assert_called_once_with(backup, {"search_seen": str(tmp_path / "seen.json")})
        error.assert_not_called()
        assert owner._exit_requested and owner._exit_forced
    else:
        _wait_for_restore(lambda: error.called)
        error.assert_called_once()
        assert "Finish recordings" in str(error.call_args.args[1])
        if phase == "late-start":
            scheduler.stop.assert_called_once_with(wait=True)
            scheduler.start.assert_called_once()
            owner._start_reminders.assert_called_once()
        else:
            scheduler.stop.assert_not_called()
            owner._stop_reminders.assert_not_called()
        stage.assert_not_called()
        owner.Close.assert_not_called()
        assert owner.IsEnabled()


def test_refused_restore_restarts_a_scheduler_whose_old_poll_is_still_running(owner, tmp_path, monkeypatch):
    now = time.time()
    waiting, release, recorded = Event(), Event(), Event()
    scheduler = dvr.DVRScheduler(
        str(tmp_path / "scheduled.json"), on_start=lambda _: (recorded.set() or 1),
        on_stop=lambda _: None, clock=lambda: now,
    )
    scheduler.add_job({"id": "next", "status": dvr.STATUS_SCHEDULED, "start_ts": now - 1, "stop_ts": now + 600})
    real_tick, real_stop = scheduler.tick, scheduler.stop

    def slow_first_tick():
        if not waiting.is_set():
            waiting.set()
            release.wait(5)
            return
        real_tick()

    monkeypatch.setattr(scheduler, "tick", slow_first_tick)
    monkeypatch.setattr(scheduler, "stop", lambda *, wait: real_stop(wait=wait, timeout=0.025))
    owner.recorder = recorder.RecordingManager()
    owner._ensure_dvr_scheduler = lambda: scheduler
    owner._stop_reminders = Mock()
    owner._start_reminders = Mock()
    owner._start_saved_searches = Mock()
    owner.Close = Mock()
    stage, error = Mock(), Mock()
    monkeypatch.setattr(ui.full_backup, "stage_restore", stage)
    monkeypatch.setattr(ui, "error_box", error)
    monkeypatch.setattr(ui, "confirm", lambda *_: True)

    scheduler.start()
    try:
        assert waiting.wait(2)
        owner._backup_import_ready({"config": {}}, None)
        _wait_for_restore(lambda: error.called)
        stage.assert_not_called()
        owner.Close.assert_not_called()
        owner._start_reminders.assert_called_once()
        owner._start_saved_searches.assert_called_once()
        assert owner.IsEnabled()
        release.set()
        _wait_for_restore(recorded.is_set)
        assert scheduler._thread is not None and scheduler._thread.is_alive()
    finally:
        release.set()
        real_stop(wait=True, timeout=None)


def _password_dialogs(monkeypatch, answers):
    """Queue (result, value) answers for the backup password prompt."""
    prompts, queue = [], list(answers)

    class FakePasswordDialog:
        def __init__(self, parent, prompt, caption, style=0):
            assert style & wx.TE_PASSWORD
            prompts.append(prompt)
            self.result, self.value = queue.pop(0)

        def GetValue(self):
            return self.value

        def Destroy(self):
            pass

    monkeypatch.setattr(ui, "TextEntryDialog", FakePasswordDialog)
    monkeypatch.setattr(ui, "show_modal", lambda dialog: dialog.result)
    boxes = []
    monkeypatch.setattr(ui, "message_box",
                        lambda text, *a, **k: boxes.append(text) or wx.ID_OK)
    return prompts, boxes


def test_backup_password_prompts_name_the_operation_and_retry(owner, monkeypatch):
    # Export: empty entry and mismatched confirmation both retry instead
    # of abandoning the operation; the prompt says a new password is
    # being created for a backup that will be imported later.
    prompts, boxes = _password_dialogs(monkeypatch, [
        (wx.ID_OK, ""), (wx.ID_OK, "first"), (wx.ID_OK, "different"),
        (wx.ID_OK, "second"), (wx.ID_OK, "second")])
    assert owner._backup_password(confirm=True, purpose="export") == "second"
    assert prompts[0].startswith("Create a new password for this settings backup.")
    assert prompts[2] == "Enter the new backup password again to confirm it:"
    assert prompts[3] == prompts[0]
    assert any("A backup password is required." in box for box in boxes)
    assert any("The passwords do not match." in box for box in boxes)
    assert all("cancel to stop" in box for box in boxes)

    # Import: the prompt asks for the existing password, and an empty
    # entry retries rather than exiting.
    prompts, boxes = _password_dialogs(monkeypatch, [(wx.ID_OK, ""), (wx.ID_OK, "old")])
    assert owner._backup_password(purpose="import") == "old"
    assert prompts == ["Enter the existing password for the backup you are importing:"] * 2

    # Recovery copy: its own new-password prompt, and cancelling stops.
    prompts, boxes = _password_dialogs(monkeypatch, [(wx.ID_CANCEL, "")])
    assert owner._backup_password(confirm=True, purpose="recovery") is None
    assert prompts[0].startswith(
        "Create a new password for the recovery copy of your current settings.")


def test_import_explains_recovery_copy_before_asking_its_password(owner, monkeypatch):
    order = []
    monkeypatch.setattr(ui, "message_box",
                        lambda text, *a, **k: order.append(("explain", text)) or wx.ID_CANCEL)
    owner._backup_password = lambda **kwargs: order.append(("password", kwargs)) or "secret"
    owner._import_full_settings()
    # Cancelling the explanation stops the import before any password
    # prompt, leaving the settings unchanged.
    assert [kind for kind, _ in order] == ["explain"]
    assert "recovery copy of your current settings" in order[0][1]
    assert "existing password" in order[0][1]

    order.clear()
    monkeypatch.setattr(ui, "message_box",
                        lambda text, *a, **k: order.append(("explain", text)) or wx.ID_OK)
    owner._backup_password = lambda **kwargs: order.append(("password", kwargs)) or None
    owner._import_full_settings()
    assert [kind for kind, _ in order] == ["explain", "password"]
    assert order[1][1] == {"confirm": True, "purpose": "recovery"}
