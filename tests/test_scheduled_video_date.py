from datetime import datetime, timezone
import subprocess
from unittest.mock import patch
import unittest

from pipeline.scheduled_video_date import protect_canonical, resolve, timestamp


def scheduled(created, cron="0 15 * * 2", **kwargs):
    return resolve(event="schedule", cron=cron, created=created,
                   now=timestamp(kwargs.pop("now", "2026-12-04T20:00:00Z")), **kwargs)


class ScheduledVideoDateTests(unittest.TestCase):
    def test_december_2_first_attempt_resolves_nominal_tuesday(self):
        p = scheduled("2026-12-02T12:58:16Z")
        self.assertEqual((p["status"], p["target_date"]), ("ready", "2026-12-01"))
        self.assertEqual(p["nominal_utc"], "2026-12-01T15:00:00+00:00")

    def test_rerun_anchors_to_immutable_run_timestamp(self):
        base = scheduled("2026-12-02T12:58:16Z")
        rerun = scheduled("2026-12-02T12:58:16Z", attempt=3, now="2026-12-15T15:00:00Z")
        self.assertEqual((base["target_date"], base["nominal_utc"]), (rerun["target_date"], rerun["nominal_utc"]))
        self.assertEqual(scheduled("", attempt=3)["reason"], "missing_stable_run_created_at")

    def test_late_or_wrong_cron_cannot_select_other_slot(self):
        self.assertEqual(scheduled("2026-12-03T00:00:00Z")["reason"], "outside_schedule_grace")
        self.assertEqual(scheduled("2026-12-01T15:01:00Z", cron="0 15 * * 5")["status"], "invalid")
        self.assertEqual(scheduled("2026-12-01T15:01:00Z", cron="invalid cron")["reason"], "unrecognized_schedule")
        self.assertEqual(scheduled("2026-12-01T15:01:00")["reason"], "invalid_run_created_at")
        self.assertEqual(scheduled("2026-12-02T21:00:00Z")["status"], "ready")
        self.assertEqual(scheduled("2026-12-02T21:00:01Z")["status"], "invalid")

    def test_missing_cron_or_created_at_has_bounded_fallback(self):
        self.assertEqual(scheduled("2026-12-01T15:01:00Z", cron="")["target_date"], "2026-12-01")
        self.assertEqual(scheduled("2026-12-02T12:58:16Z", cron="")["status"], "invalid")
        self.assertEqual(scheduled("", now="2026-12-01T15:12:00Z")["origin"], "first_attempt_clock")
        self.assertEqual(scheduled("", now="2026-12-02T12:58:16Z")["status"], "invalid")

    def test_manual_has_existing_recent_window_behavior(self):
        common = {"event": "workflow_dispatch", "cron": "", "created": "",
                  "now": datetime(2026, 12, 3, 3, tzinfo=timezone.utc)}
        self.assertEqual(resolve(**common, source_mode="recent_window")["target_date"], "2026-12-02")
        self.assertEqual(resolve(**common, manual_date="2026-12-02", source_mode="scheduled_window")["status"], "invalid")
        self.assertEqual(resolve(**common, manual_date="2026-12-01", source_mode="scheduled_window")["status"], "ready")
        self.assertEqual(resolve(**common, manual_date="2026-02-30")["reason"], "invalid_manual_date")
        self.assertEqual(resolve(**common, manual_date="20261202")["reason"], "invalid_manual_date")

    @patch("pipeline.scheduled_video_date.subprocess.run")
    def test_protect_canonical_skips_existing_and_fails_closed(self, run):
        ready = scheduled("2026-12-01T15:01:00Z")
        run.side_effect = [subprocess.CompletedProcess([], 0),
                           subprocess.CompletedProcess([], 0, stdout="tree scripts/2026-12-01\n")]
        self.assertEqual(protect_canonical(ready, "refs/heads/main")["status"], "skipped")
        run.side_effect = [subprocess.CompletedProcess([], 0), subprocess.CompletedProcess([], 0, stdout="")]
        self.assertEqual(protect_canonical(ready, "refs/heads/main")["status"], "ready")
        run.side_effect = [subprocess.CompletedProcess([], 1)]
        self.assertEqual(protect_canonical(ready, "refs/heads/main")["reason"], "canonical_duplicate_check_unavailable")
