import json
from datetime import datetime, timedelta

from tools import get_busy

WORK_START, WORK_END = 9, 21   # working window 9:00-21:00
MIN_SLOT_HOURS = 1             # ignore gaps shorter than 1 hour


def free_slots(start_day: str, end_day: str):
    """Free slots = working window minus busy time, skipping Sundays."""
    busy = json.loads(get_busy(start_day, end_day))
    busy = sorted(
        (datetime.fromisoformat(b["start"]), datetime.fromisoformat(b["end"]))
        for b in busy
    )

    day = datetime.fromisoformat(start_day)
    end = datetime.fromisoformat(end_day)
    slots = []
    while day < end:
        if day.weekday() != 6:  # 6 = Sunday
            cursor = day.replace(hour=WORK_START)
            window_end = day.replace(hour=WORK_END)
            for b_start, b_end in busy:
                if b_end <= cursor or b_start >= window_end:
                    continue
                if b_start > cursor:
                    slots.append((cursor, b_start))
                cursor = max(cursor, b_end)
            if cursor < window_end:
                slots.append((cursor, window_end))
        day += timedelta(days=1)

    return [(s, e) for s, e in slots if e - s >= timedelta(hours=MIN_SLOT_HOURS)]


if __name__ == "__main__":
    for s, e in free_slots("2026-11-02", "2026-11-10"):
        hours = (e - s).total_seconds() / 3600
        print(f"{s:%a %Y-%m-%d}  {s:%H:%M}-{e:%H:%M}  ({hours:.1f} h)")