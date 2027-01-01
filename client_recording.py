"""What is said when a recording finishes.

Split out of main.IPTVClient: the success/failure/warning reports and the
deferred-notification queue. IPTVClient inherits RecordingReportsMixin, so
every call site and main.IPTVClient.<name> still resolves.
"""

import logging
import os
import time

import wx
import dvr
import recording_limits
import recording_outcome

from i18n import gettext as _
from accessible_tools_ui import ChoiceDialog

LOG = logging.getLogger("EPG.ui")


def _recording_produced_media(rec) -> bool:
    """True when the capture left a file with bytes in it.

    ffmpeg exits 0 when the stream closes before it writes a frame, and the
    report said "Recording saved" pointing at nothing.
    """
    try:
        return os.path.getsize(rec.out_path) > 0
    except OSError:
        return False


class RecordingReportsMixin:

    def _drain_deferred_notifications(self) -> None:
        """Show notifications queued while a modal box was open (FIFO)."""
        queue = self._deferred_notifications()
        while queue and not self._modal_box_is_open():
            message, caption, style, parent, on_dismiss = queue.pop(0)
            try:
                self._show_message_box(message, caption, style, parent=parent, on_dismiss=on_dismiss)
            except Exception:
                # One bad entry must not swallow the rest of the queue.
                LOG.exception("Deferred notification %r could not be shown", caption)

    def _configure_recording_notices(self, _event=None):
        from modal_guard import message_box, show_modal
        import user_guide

        title = _("Recording Notifications...")
        keys = ("dialog", "speech", "history")
        labels = [_("Show a dialog"), _("Announce and save in history"), _("Save in history only")]
        current = self.config.get("recording_success_notification", "dialog")
        with ChoiceDialog(self, _("When a recording starts or finishes successfully:"),
                                    title, labels) as dialog:
            user_guide.set_help_topic(dialog, "recordings")
            dialog.SetSelection(keys.index(current) if current in keys else 0)
            if show_modal(dialog) == wx.ID_OK and dialog.GetSelection() >= 0:
                try:
                    choice = keys[dialog.GetSelection()]
                    self._save_tool_setting("recording_success_notification", lambda old: choice)
                except OSError as error:
                    message_box(str(error), title, wx.OK | wx.ICON_ERROR, parent=self)

    def _report_recording_success(self, message, caption, spoken):
        mode = getattr(self, "config", {}).get("recording_success_notification")
        if mode not in ("speech", "history"):
            self._show_or_queue_message_box(message, caption, wx.OK | wx.ICON_INFORMATION)
            return
        import named_bookmarks

        self._notification_history = named_bookmarks.notification(
            getattr(self, "_notification_history", []), caption, message)
        if mode == "speech":
            from live_announce import speak
            speak(spoken)

    def _report_recording_saved(self, rec) -> None:
        """Recording finished cleanly: notify, or queue the box if one is up."""
        message = _("Recording saved:\n{path}").format(path=rec.out_path)
        RecordingReportsMixin._report_recording_success(self, message, _("Recording Complete"),
                                                       _("Recording saved: {title}").format(title=getattr(rec, "title", "") or rec.out_path))

    def _report_nothing_recorded(self, rec) -> None:
        """ffmpeg exited 0 having written nothing: say so, do not say "saved"."""
        self._show_or_queue_message_box(
            _("Nothing was recorded: the stream ended before it wrote anything."),
            _("Recording Warning"), wx.OK | wx.ICON_WARNING)

    def _report_recording_warning(self, rec, rc: int) -> None:
        self._show_or_queue_message_box(
            _("Recording stopped, but ffmpeg reported code {code}.\n\n{detail}\n\nFile:\n{path}").format(
                code=rc, detail=self._recording_failure_detail(rec), path=rec.out_path),
            _("Recording Warning"), wx.OK | wx.ICON_WARNING)

    def _report_recording_error(self, rec, rc: int) -> None:
        detail = self._recording_failure_detail(rec)
        if getattr(rec, "fmt", "") == "provider_mka" and not rec.stopped_by_user:
            # The MKA preset copies the audio verbatim and never transcodes:
            # when the source cannot be copied into the container, say so
            # plainly and point at another audio format instead of silently
            # substituting one.
            detail = _("The audio could not be copied into an MKA container, "
                       "so nothing was recorded and nothing was transcoded. "
                       "Choose another audio format from Recordings > Recording "
                       "Format and try again.\n\n{detail}").format(detail=detail)
        self._show_or_queue_message_box(
            _("Recording of {name} ended unexpectedly (code {code}).\n\n{detail}").format(
                name=rec.title, code=rc, detail=detail),
            _("Recording Error"), wx.OK | wx.ICON_ERROR)

    def _hand_over_recording(self, job, channel, key) -> bool:
        """Free the account's connection when only an earlier programme's padding holds it.

        Two programmes back to back overlap by their padding, and on an account
        with one connection the second recording was refused. Only padding is
        ever cut. Runs on the starting job's own thread, and returns True once
        an earlier recording has given way.
        """
        scheduler = getattr(self, "dvr_scheduler", None)
        if scheduler is None:
            return False
        active = self.recorder.list_active()
        if key and self.recorder.has_active_connection(key):
            holders = [rec for rec in active if rec.connection_key == key]
        else:
            account = recording_limits.channel_key(channel, self.config)
            limit = recording_limits.normalize(self.config.get("recording_connection_limits")).get(account, 0)
            holders = [rec for rec in active if account and rec.metadata.get("recording_account") == account
                       and getattr(rec, "buffer_lease", None) is None]
            if not limit or len(holders) < limit:
                return False
        starts = dvr.programme_window(job)[0]
        ending = []
        for rec in holders:
            earlier = scheduler.get_job(str(rec.metadata.get("dvr_job_id") or ""))
            if earlier and earlier.get("status") in {dvr.STATUS_RECORDING, dvr.STATUS_STOPPING}:
                ends = dvr.programme_window(earlier)[1]
                if ends <= starts:
                    ending.append((ends, rec.id, rec, earlier))
        if not ending:
            return False
        ends, _id, rec, earlier = min(ending, key=lambda row: row[:2])

        def still_wanted():
            return (scheduler.get_job(str(job.get("id"))) or {}).get("status") == dvr.STATUS_RECORDING

        while time.time() < ends:
            if not still_wanted():
                return False
            time.sleep(min(1.0, max(0.0, ends - time.time())))
        if not still_wanted():
            return False
        LOG.info("Scheduled recording %s takes over the connection of %s", job.get("id"), earlier.get("id"))
        rec.metadata["handed_over_at"] = ends
        scheduler.stop_for_handover(str(earlier.get("id")))
        deadline = time.time() + 60
        while rec.process.poll() is None:
            if time.time() >= deadline:
                return False
            time.sleep(0.1)
        if key:
            import catchup_direct
            catchup_direct.settle_media_session()
        return True

    def _on_recording_finished(self, rec, rc):
        suppressed = getattr(self, "_suppress_recording_notifications", False)
        outcome = recording_outcome.classify(rec, rc)
        job_id = None
        try:
            job_id = rec.metadata.get("dvr_job_id")
        except Exception:
            job_id = None
        if job_id:
            scheduler = self._ensure_dvr_scheduler(start=not suppressed)
            current = scheduler.get_job(str(job_id)) or {}
            expected = None
            # Padding given up to a neighbouring programme is not a missing part.
            start = rec.metadata.get("took_over_at", current.get("start_ts"))
            stop = rec.metadata.get("handed_over_at", current.get("stop_ts"))
            if stop and type(start) in (int, float):
                expected = max(0, float(stop) - start)
            outcome = recording_outcome.classify(
                rec, rc, planned_seconds=expected, scheduled_start=start)
            detail = "\n".join(rec.stderr_tail[-6:])
            produced = _recording_produced_media(rec)
            if suppressed and getattr(rec, "stop_reason", "") == "exit":
                message = _("Stopped because the app exited.")
            elif rc:
                message = detail
            elif outcome == "partial":
                message = _("The recording did not cover the full scheduled time.")
            else:
                message = "" if produced else _("Nothing was recorded: the stream ended before it wrote anything.")
            scheduler.mark_finished(
                str(job_id),
                success=outcome == "completed",
                output_path=rec.out_path,
                message=message,
                outcome=outcome,
            )
        rec.outcome = outcome
        if getattr(self, "_suppress_recording_notifications", False):
            return
        shared = (getattr(self, "_shared_recordings", None) or {}).pop(rec.id, None)
        if shared:
            # The player was watching this recording's copy of the stream.
            wx.CallAfter(self._end_shared_playback, shared)
        # Called from the recorder's watcher thread, so the check has to be
        # marshalled onto the UI thread like the report below.
        wx.CallAfter(self._maybe_shutdown_after_recordings)

        wx.CallAfter(self._sync_internal_player_record_state)

        def report():
            if outcome == "partial":
                self._show_or_queue_message_box(
                    _("Only part of the programme was recorded. The available file has been kept:\n{path}").format(path=rec.out_path),
                    _("Recording Warning"), wx.OK | wx.ICON_WARNING)
            elif rc == 0 and _recording_produced_media(rec):
                self._report_recording_saved(rec)
            elif rc == 0 and not rec.stopped_by_user:
                self._report_nothing_recorded(rec)
            elif rec.stopped_by_user:
                self._report_recording_warning(rec, rc)
            else:
                self._report_recording_error(rec, rc)
            self._drain_deferred_notifications()
        wx.CallAfter(report)

    def _recording_failure_detail(self, rec) -> str:
        """What ffmpeg said, plus where the rest of what it said was written."""
        lines = list(rec.stderr_tail[-6:]) or [_("No ffmpeg details were reported.")]
        counts = getattr(rec, "problem_counts", None)
        if counts and any(counts.values()):
            lines.insert(0, _(
                "{warnings} warnings, {errors} errors and {fatals} fatal "
                "errors were logged in total.").format(
                    warnings=counts.get("warnings", 0),
                    errors=counts.get("errors", 0),
                    fatals=counts.get("fatals", 0)))
        log_path = getattr(rec, "log_path", "")
        if log_path and os.path.exists(log_path):
            lines.append("")
            lines.append(_("Full ffmpeg log:\n{path}").format(path=log_path))
        return "\n".join(lines)
