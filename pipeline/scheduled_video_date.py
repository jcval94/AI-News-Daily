"""Resolve a Video Kit target without guessing a scheduled episode date."""
from __future__ import annotations

import argparse
from datetime import date, datetime, time, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

LOCAL = ZoneInfo("America/Mexico_City")
SCHEDULES = {"0 15 * * 2": 1, "0 15 * * 5": 4}  # Python weekdays
GRACE = timedelta(hours=30)


def timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timezone required")
    return parsed.astimezone(timezone.utc)


def resolve(*, event: str, cron: str, created: str, now: datetime, attempt: int = 1,
            manual_date: str = "", source_mode: str = "") -> dict:
    base = {"event": event, "event_cron": cron, "run_created_at": created, "run_attempt": attempt,
            "max_delay_hours": GRACE.total_seconds() / 3600}

    def result(status: str, origin: str, reason: str, target: date | None = None, **extra) -> dict:
        return {**base, **extra, "status": status, "origin": origin, "reason": reason,
                "target_date": target.isoformat() if target else ""}

    if event == "workflow_dispatch":
        try:
            if manual_date and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", manual_date):
                raise ValueError("non-canonical date")
            target = date.fromisoformat(manual_date) if manual_date else now.astimezone(LOCAL).date()
        except ValueError:
            return result("invalid", "manual_input", "invalid_manual_date")
        if source_mode == "scheduled_window" and target.weekday() not in SCHEDULES.values():
            return result("invalid", "manual_input", "manual_scheduled_window_requires_tuesday_or_friday", target)
        return result("ready", "manual_input" if manual_date else "current_local_date", "manual_target", target)
    if event != "schedule":
        return result("invalid", "unknown", "unsupported_event")
    normalized = " ".join(cron.split())
    if normalized and normalized not in SCHEDULES:
        return result("invalid", "event_cron", "unrecognized_schedule")
    wall_fallback = not created
    if wall_fallback and (attempt != 1 or not normalized):
        return result("invalid", "missing_event_metadata", "missing_stable_run_created_at")
    try:
        anchor = timestamp(created) if created else now.astimezone(timezone.utc)
    except ValueError:
        return result("invalid", "scheduled_run_created_at", "invalid_run_created_at")
    weekday = SCHEDULES[normalized] if normalized else anchor.astimezone(LOCAL).weekday()
    if weekday not in SCHEDULES.values():
        return result("invalid", "scheduled_run_created_at", "missing_cron_on_non_scheduled_weekday")
    past = (anchor.weekday() - weekday) % 7
    instant = datetime.combine(anchor.date() - timedelta(days=past), time(15), tzinfo=timezone.utc)
    if instant > anchor:
        instant -= timedelta(days=7)
    age = anchor - instant
    details = {"nominal_utc": instant.isoformat(), "delay_seconds": int(age.total_seconds())}
    target = instant.astimezone(LOCAL).date()
    if age > GRACE:
        return result("invalid", "event_cron", "outside_schedule_grace", target, **details)
    if wall_fallback and anchor.astimezone(LOCAL).date() != target:
        return result("invalid", "first_attempt_clock", "cannot_recover_cross_day_without_created_at", target, **details)
    origin = ("first_attempt_clock" if wall_fallback else "scheduled_event_cron"
              if normalized else "scheduled_run_created_at")
    return result("ready", origin, "scheduled_target", target, **details)


def protect_canonical(payload: dict, ref: str) -> dict:
    """Require a fresh remote check before spending model tokens on a scheduled run."""
    if payload["event"] != "schedule" or payload["status"] != "ready":
        return payload
    if not ref or not ref.startswith("refs/heads/"):
        return {**payload, "status": "invalid", "reason": "invalid_schedule_branch"}
    try:
        fetched = subprocess.run(["git", "fetch", "--no-tags", "origin", ref],
                                 check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
        if fetched.returncode:
            raise OSError("branch refresh failed")
        target = payload["target_date"]
        tracked = subprocess.run(
            ["git", "ls-tree", "FETCH_HEAD", "--", f"scripts/{target}", f"multimedia/{target}"],
            capture_output=True, text=True, check=True, timeout=15,
        )
        if tracked.stdout.strip():
            return {**payload, "status": "skipped", "reason": "scheduled_episode_already_present"}
    except (OSError, subprocess.SubprocessError):
        return {**payload, "status": "invalid", "reason": "canonical_duplicate_check_unavailable"}
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnostic", type=Path, required=True)
    parser.add_argument("--now", help="ISO timestamp used for deterministic offline tests")
    args = parser.parse_args()
    payload = resolve(event=os.environ.get("EVENT_NAME", ""), cron=os.environ.get("EVENT_CRON", ""),
                      created=os.environ.get("ORIGINAL_CREATED_AT", ""),
                      now=timestamp(args.now) if args.now else datetime.now(timezone.utc),
                      attempt=int(os.environ.get("RUN_ATTEMPT") or "1"),
                      manual_date=os.environ.get("MANUAL_TARGET_DATE", ""),
                      source_mode=os.environ.get("MANUAL_SOURCE_MODE", ""))
    payload = protect_canonical(payload, os.environ.get("GITHUB_REF", ""))
    args.diagnostic.parent.mkdir(parents=True, exist_ok=True)
    args.diagnostic.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    # Raw event payload values are JSON only; they never cross the output command boundary.
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as out:
        for key, val in {"target_date": payload["target_date"], "date_origin": payload["origin"],
                         "resolution": payload["status"], "reason": payload["reason"],
                         "diagnostic_path": args.diagnostic.as_posix()}.items():
            print(f"{key}={val}", file=out)
    print("Video Kit date resolution:", payload["status"], payload["target_date"], payload["reason"])


if __name__ == "__main__":
    main()
