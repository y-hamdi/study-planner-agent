from checker import check_plan


def blk(task, day, start, end):
    return {"task": task, "start": f"2026-11-{day:02d}T{start}", "end": f"2026-11-{day:02d}T{end}"}


GOOD = [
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
]


def show(name, blocks, shortfalls=()):
    problems = check_plan(blocks, shortfalls)
    print(f"{name}: {'PASS' if not problems else 'FAIL'}")
    for p in problems:
        print("   -", p)


show("good plan", GOOD)
show("overlaps the work shift", [blk("Quiz 4", 3, "13:00", "15:00")] + GOOD[1:])
show("Sunday block", [blk("Quiz 4", 8, "10:00", "12:00")] + GOOD[1:])
show("3-hour block", [blk("Quiz 4", 3, "18:00", "21:00")] + GOOD[1:])
show("too late for the deadline", [blk("Quiz 4", 12, "18:00", "20:00")] + GOOD[1:])
show("missing hours", GOOD[:-1])
show("missing hours but reported", GOOD[:-1], ["M3 project"])