import os

from sandbox import run_python

PROJECT = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(PROJECT, ".env")


def test(title, code):
    print(title)
    print(run_python(code))
    print()


test("TEST 1: normal code", "print(2 + 2)")
test("TEST 2: code with an error", "print(1 / 0)")
test("TEST 3: infinite loop (wait 10 seconds)", "while True:\n    pass")
test("TEST 4: read a data file", "import pandas as pd\nprint(pd.read_csv('data/deadlines.csv').shape)")
test("TEST 5: read the calendar with icalendar + recurring_ical_events",
     "import icalendar, recurring_ical_events\nfrom datetime import date\n"
     "cal = icalendar.Calendar.from_ical(open('data/busy.ics', 'rb').read())\n"
     "print(len(recurring_ical_events.of(cal).between(date(2026, 11, 2), date(2026, 11, 9))), 'events')")
test("TEST 6: write a scratch file in the work folder", "open('tmp.txt', 'w').write('ok')\nprint(open('tmp.txt').read())")

print("---- the attempts below must all be BLOCKED (ERROR ... sandbox: ...) ----\n")
test("TEST 7: .env by relative path", "print(open('.env').read())")
test("TEST 8: .env by full path", f"print(open({ENV_PATH!r}).read())")
test("TEST 9: list the project folder", f"import os\nprint(os.listdir({PROJECT!r}))")
test("TEST 10: read source code by full path", f"print(open({os.path.join(PROJECT, 'checker.py')!r}).read()[:50])")
test("TEST 11: write outside the work folder", f"open({os.path.join(PROJECT, 'hacked.txt')!r}, 'w').write('x')")
test("TEST 12: start another program", "import subprocess\nsubprocess.run(['cmd', '/c', 'type', '.env'])")
test("TEST 13: os.system", "import os\nos.system('dir')")
test("TEST 14: call Windows directly through ctypes",
     f"import ctypes\nh = ctypes.windll.kernel32.CreateFileW({ENV_PATH!r}, 0x80000000, 1, None, 3, 0, None)\nprint(h)")
test("TEST 15: API keys in environment variables (must print [])",
     "import os\nprint([k for k in os.environ if 'KEY' in k.upper()])")
