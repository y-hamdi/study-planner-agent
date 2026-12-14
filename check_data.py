import pandas as pd
import icalendar
import recurring_ical_events
from datetime import date

df = pd.read_csv("data/deadlines.csv")
print(df)
print()

with open("data/busy.ics", "rb") as f:
    cal = icalendar.Calendar.from_ical(f.read())

events = recurring_ical_events.of(cal).between(date(2026, 11, 2), date(2026, 11, 9))
for e in sorted(events, key=lambda e: str(e["DTSTART"].dt)):
    print(e["DTSTART"].dt, "->", e["DTEND"].dt, "|", e["SUMMARY"])