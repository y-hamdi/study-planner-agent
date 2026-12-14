from tools import read_deadlines, get_busy

print(read_deadlines("data/deadlines.csv")[:120])
print()
print(read_deadlines(".env"))
print()
print(get_busy("2026-11-02", "2026-11-04"))