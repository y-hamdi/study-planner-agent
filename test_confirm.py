import json
import os

from tools import create_events, get_pending, propose_plan


def blk(task, day, start, end):
    return {"task": task, "start": f"2026-11-{day:02d}T{start}", "end": f"2026-11-{day:02d}T{end}"}


# The same valid plan as GOOD in test_checker.py: it passes all six rules
blocks = json.dumps([
    blk("Quiz 4", 3, "18:00", "20:00"),
    blk("Problem set 6", 4, "12:00", "14:00"),
    blk("Problem set 6", 5, "18:00", "20:00"),
    blk("Essay draft", 6, "12:00", "14:00"),
    blk("Essay draft", 9, "12:00", "14:00"),
    blk("Essay draft", 10, "18:00", "20:00"),
    blk("M3 project", 11, "12:00", "14:00"),
    blk("M3 project", 13, "12:00", "14:00"),
    blk("M3 project", 16, "12:00", "14:00"),
    blk("M3 project", 17, "18:00", "20:00"),
    blk("M3 project", 18, "12:00", "14:00"),
])

if os.path.exists("plan.ics"):
    os.remove("plan.ics")

print(propose_plan(blocks))
print(create_events("WRONG"))
print("plan.ics exists:", os.path.exists("plan.ics"))  # expected: False
print(create_events(get_pending()["token"]))
print("plan.ics exists:", os.path.exists("plan.ics"))  # expected: True
print(create_events("WRONG"))
