import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, time, timedelta

import icalendar
import pandas as pd
from dateutil import parser as dateparser

from tools import DATA_DIR, get_busy

TODAY = datetime(2026, 11, 2)
WORK_START, WORK_END = time(9, 0), time(21, 0)
MIN_BLOCK_MIN, MAX_BLOCK_MIN = 60, 120
MAX_DAY_MIN = 180
BUFFER = timedelta(hours=24)
DEFAULT_HOURS = [("quiz", 2), ("problem set", 4), ("essay", 6), ("project", 10), ("lab", 3)]
PREFIX = "Study: "


def parse_due(text) -> datetime:
    """Parse mixed date formats. A date without a time means 23:59."""
    text = str(text).strip()
    has_time = bool(re.search(r"\d\s*:\s*\d\d|\b\d{1,2}\s*(am|pm)\b", text, re.I))
    due = dateparser.parse(text, default=datetime(2026, 1, 1))
    if not has_time:
        due = due.replace(hour=23, minute=59)
    return due


def load_tasks(path: str = "") -> dict:
    """Clean tasks: drop duplicates, fill missing estimates, skip past-due ones
    and ones whose due date cannot be read (those cannot be scheduled)."""
    df = pd.read_csv(path or os.path.join(DATA_DIR, "deadlines.csv"), encoding="utf-8-sig")
    df["est_hours"] = pd.to_numeric(df["est_hours"], errors="coerce")
    df = df.sort_values("est_hours", na_position="last").drop_duplicates(["course", "task"], keep="first")
    tasks = {}
    for _, r in df.iterrows():
        est = r["est_hours"]
        if pd.isna(est):
            est = next((h for key, h in DEFAULT_HOURS if key in str(r["task"]).lower()), 2)
        try:
            due = parse_due(r["due"])
        except (ValueError, OverflowError):
            continue  # unreadable due date (e.g. "TBD"): not scheduled
        if due < TODAY:
            continue  # already past due: not scheduled
        tasks[str(r["task"])] = {"course": r["course"], "due": due, "hours": float(est)}
    return tasks


def check_plan(blocks, shortfalls=()) -> list:
    """Return a list of problems. An empty list means all six rules pass."""
    problems = []
    tasks = load_tasks()
    items = sorted(
        (
            (str(b["task"]), datetime.fromisoformat(str(b["start"])), datetime.fromisoformat(str(b["end"])))
            for b in blocks
        ),
        key=lambda x: x[1],
    )

    # Rule 1: no overlap with busy time
    if items:
        first = items[0][1].date()
        last = max(e for _, _, e in items).date() + timedelta(days=1)
        busy = [
            (datetime.fromisoformat(x["start"]), datetime.fromisoformat(x["end"]), x["title"])
            for x in json.loads(get_busy(first.isoformat(), last.isoformat()))
        ]
        for task, s, e in items:
            for b_start, b_end, title in busy:
                if s < b_end and b_start < e:
                    problems.append(f"Rule 1: '{task}' {s:%a %b %d %H:%M}-{e:%H:%M} overlaps busy '{title}'")

    # Rule 2: inside 9:00-21:00, never on a Sunday
    for task, s, e in items:
        if s.weekday() == 6:
            problems.append(f"Rule 2: '{task}' is on a Sunday ({s:%b %d})")
        if e <= s or e.date() != s.date() or s.time() < WORK_START or e.time() > WORK_END:
            problems.append(f"Rule 2: '{task}' {s:%b %d %H:%M}-{e:%H:%M} is outside 9:00-21:00")

    # Rule 3: blocks of 1-2 h, at most 3 h per day
    per_day = defaultdict(float)
    for task, s, e in items:
        minutes = (e - s).total_seconds() / 60
        per_day[s.date()] += minutes
        if not MIN_BLOCK_MIN <= minutes <= MAX_BLOCK_MIN:
            problems.append(f"Rule 3: '{task}' {s:%b %d %H:%M} is {minutes / 60:g} h long (must be 1 to 2 h)")
    for day, minutes in per_day.items():
        if minutes > MAX_DAY_MIN:
            problems.append(f"Rule 3: {day} has {minutes / 60:g} h of study (max 3 h per day)")

    # Rule 4: done at least 24 h before the due time
    for task, s, e in items:
        info = tasks.get(task)
        if info is None:
            problems.append(f"Rule 4: '{task}' is not an open task in deadlines.csv (unknown name, or already past due)")
        elif e > info["due"] - BUFFER:
            problems.append(
                f"Rule 4: '{task}' ends {e:%b %d %H:%M}, later than 24 h before its due time ({info['due']:%b %d %H:%M})"
            )

    # Rule 5: hours = estimate, or the task is in the shortfall list
    hours = defaultdict(float)
    for task, s, e in items:
        hours[task] += (e - s).total_seconds() / 3600
    reported = set(shortfalls)
    for task, info in tasks.items():
        got = hours.get(task, 0.0)
        if abs(got - info["hours"]) > 0.01 and task not in reported:
            problems.append(
                f"Rule 5: '{task}' has {got:g} h scheduled but needs {info['hours']:g} h and is not in the shortfall list"
            )

    # Rule 6 (part 1): blocks do not overlap each other
    latest_end = None
    for task, s, e in items:
        if latest_end is not None and s < latest_end:
            problems.append(f"Rule 6: '{task}' {s:%b %d %H:%M} overlaps another block")
        if latest_end is None or e > latest_end:
            latest_end = e

    return problems


def blocks_from_ics(path: str) -> list:
    with open(path, "rb") as f:
        cal = icalendar.Calendar.from_ical(f.read())
    blocks = []
    for e in cal.walk("VEVENT"):
        summary = str(e["SUMMARY"])
        task = summary[len(PREFIX):] if summary.startswith(PREFIX) else summary
        blocks.append({"task": task, "start": e["DTSTART"].dt.isoformat(), "end": e["DTEND"].dt.isoformat()})
    return blocks


if __name__ == "__main__":
    # Usage: python checker.py plan.ics ["Task one" "Task two"]   (tasks = reported shortfalls)
    path = sys.argv[1] if len(sys.argv) > 1 else "plan.ics"
    try:
        blocks = blocks_from_ics(path)  # Rule 6 (part 2): the file must parse cleanly
    except Exception as ex:
        print(f"FAIL: {path} cannot be read as a calendar file ({ex})")
        sys.exit(1)
    problems = check_plan(blocks, sys.argv[2:])
    if problems:
        print(f"FAIL: {len(problems)} problem(s)")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print(f"PASS: {len(blocks)} blocks, all six rules satisfied")
