import os
import shutil
import subprocess
import sys
import tempfile

from tools import DATA_DIR  # data/ or the current scenario's folder

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "sandbox_guard.py")  # blocks file access outside the temp folder
TIMEOUT_SECONDS = 10
MAX_OUTPUT_CHARS = 5000


def run_python(code: str) -> str:
    """Run Python code in a separate process and return its output.

    Use this for ALL date arithmetic, parsing and scheduling. Never compute
    these in your head. The code runs with a 10 second timeout in a work
    folder that contains only data/ (deadlines.csv, busy.ics,
    preferences.txt): use relative paths like data/deadlines.csv. Files
    outside it cannot be read. Use print() to show results.
    Returns 'OK:' followed by the printed output, or 'ERROR:' followed by
    the traceback so you can fix your code and try again.
    """
    # Never give the generated code access to API keys
    env = {k: v for k, v in os.environ.items() if "KEY" not in k.upper()}
    env["PYTHONIOENCODING"] = "utf-8"

    # Run inside a temp folder that holds only a copy of data/. sandbox_guard.py
    # then blocks reading anything outside it (except Python's own libraries),
    # so the code cannot reach .env or the project files, even by full path
    with tempfile.TemporaryDirectory() as tmp:
        if os.path.isdir(DATA_DIR):
            shutil.copytree(DATA_DIR, os.path.join(tmp, "data"))
        script = os.path.join(tmp, "snippet.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write(code)
        try:
            result = subprocess.run(
                # -I: ignore PYTHON* variables and the user's site folder
                [sys.executable, "-I", GUARD, script],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=TIMEOUT_SECONDS,
                cwd=tmp,
                env=env,
            )
        except subprocess.TimeoutExpired:
            return f"ERROR: timeout, the code ran longer than {TIMEOUT_SECONDS} seconds."

    if result.returncode != 0:
        return ("ERROR:\n" + result.stderr)[:MAX_OUTPUT_CHARS]
    return ("OK:\n" + (result.stdout or "(no output)"))[:MAX_OUTPUT_CHARS]