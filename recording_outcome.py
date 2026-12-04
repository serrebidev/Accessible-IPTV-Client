"""Conservative, GUI-independent classification of completed captures."""
import math
import os

# Shared with the DVR watchdog, including when the stored format is remapped.
FINALIZE_TIMEOUT_CAP_SECONDS = 3600.0
TERMINATE_GRACE_SECONDS = 15.0


def archive_ended_early(rec):
    """Compare FFmpeg's media time with the unpadded archive window."""
    if getattr(rec, "stopped_by_user", False):
        return False
    written = getattr(rec, "media_written_seconds", None)
    if written is None:
        return False
    metadata = getattr(rec, "metadata", None) or {}
    try:
        expected = float(metadata.get("expected_media_seconds") or 0.0)
    except (TypeError, ValueError, OverflowError):
        return False
    return math.isfinite(expected) and expected > 0 and written < expected * 0.95


def classify(rec, returncode, *, exiting=False, planned_seconds=None, scheduled_start=None):
    try:
        produced = os.path.getsize(rec.out_path) > 0
    except OSError:
        produced = False
    if not produced:
        return "failed"
    if getattr(rec, "finalize_timed_out", False) or getattr(rec, "detached", False):
        return "partial"
    reason = getattr(rec, "stop_reason", "")
    if reason == "exit":
        return "stopped" if returncode == 0 else "partial"
    if exiting:
        return "partial"
    if reason == "storage":
        return "partial"
    if getattr(rec, "stopped_by_user", False) and reason != "scheduled":
        return "stopped"
    if returncode != 0:
        return "partial"
    if (getattr(rec, "metadata", None) or {}).get("catchup"):
        return "partial" if archive_ended_early(rec) else "completed"
    expected = planned_seconds if planned_seconds is not None else getattr(rec, "planned_seconds", None)
    started = getattr(rec, "started_at", None)
    if (type(scheduled_start) in (int, float) and type(started) in (int, float)
            and started - scheduled_start > 5):
        return "partial"
    written = getattr(rec, "media_written_seconds", None)
    if written is None:
        ended = getattr(rec, "ended_at", None)
        if type(started) in (int, float) and type(ended) in (int, float):
            written = max(0, ended - started)
    if (isinstance(expected, (int, float)) and isinstance(written, (int, float))
            and math.isfinite(expected) and math.isfinite(written) and expected > 0
            and written + max(5.0, min(30.0, expected * 0.02)) < expected):
        return "partial"
    return "completed"
