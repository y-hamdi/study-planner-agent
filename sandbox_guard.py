"""Start-up guard for code run by sandbox.run_python.

Usage: python -I sandbox_guard.py <snippet.py>

Before the snippet runs, an audit hook (PEP 578) is installed that:
- lets the code READ only files in its own temp folder (the snippet's folder,
  which holds a copy of data/) and in the Python installation (so imports of
  pandas, icalendar, ... still work);
- lets the code WRITE, delete or rename only inside its temp folder;
- blocks starting programs, loading native libraries with ctypes, network
  access and the Windows registry.

Audit hooks cannot be removed once installed. This is a guard against an LLM
wandering through the disk, not a full OS-level sandbox: os.stat / os.path.exists
are not audited, so the code can learn that a file exists, but not read it.
"""
import os
import runpy
import sys

SCRIPT = os.path.realpath(sys.argv[1])
WORK = os.path.dirname(SCRIPT)
READ_ROOTS = {os.path.realpath(p) for p in (WORK, sys.prefix, sys.base_prefix, sys.exec_prefix)}

BLOCKED_EVENTS = (
    "subprocess.Popen", "os.system", "os.exec", "os.spawn", "os.posix_spawn",
    "os.startfile", "os.kill", "ctypes.", "socket.", "urllib.Request", "winreg.",
)
READ, WRITE = "read", "write"
PATH_EVENTS = {  # event -> (argument index, access) for each path argument
    "os.listdir": ((0, READ),), "os.scandir": ((0, READ),),
    "os.remove": ((0, WRITE),), "os.rmdir": ((0, WRITE),), "os.mkdir": ((0, WRITE),),
    "os.rename": ((0, WRITE), (1, WRITE)), "os.truncate": ((0, WRITE),), "os.chmod": ((0, WRITE),),
    "shutil.copyfile": ((0, READ), (1, WRITE)), "shutil.copytree": ((0, READ), (1, WRITE)),
    "shutil.move": ((0, WRITE), (1, WRITE)), "shutil.rmtree": ((0, WRITE),),
}
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC


def _inside(path, roots) -> bool:
    if path is None or isinstance(path, int):  # already-open file descriptor
        return True
    try:
        real = os.path.realpath(os.fsdecode(path))
    except (TypeError, ValueError):
        return False
    return any(real == r or real.startswith(r + os.sep) for r in roots)


def _deny(what):
    raise PermissionError(f"sandbox: {what} is not allowed. Only the data/ folder can be used.")


def _hook(event, args):
    if event.startswith(BLOCKED_EVENTS):
        _deny(event)
    if event == "open":
        path, mode, flags = args
        writing = (isinstance(mode, str) and any(c in mode for c in "wax+")) or (flags or 0) & WRITE_FLAGS
        if not _inside(path, {WORK} if writing else READ_ROOTS):
            _deny(f"opening {path!r}")
    elif event in PATH_EVENTS:
        for i, access in PATH_EVENTS[event]:
            roots = {WORK} if access == WRITE else READ_ROOTS
            if i < len(args) and not _inside(args[i], roots):
                _deny(f"{event} on {args[i]!r}")


# Load the libraries the snippets use BEFORE the hook is on: numpy and dateutil
# load Windows system DLLs through ctypes while importing, which the hook blocks.
import traceback  # noqa: E402
import dateutil.parser, dateutil.tz  # noqa: E402,F401
import icalendar, recurring_ical_events  # noqa: E402,F401
import pandas  # noqa: E402,F401

sys.argv = [SCRIPT]
sys.addaudithook(_hook)
try:
    runpy.run_path(SCRIPT, run_name="__main__")
except SystemExit:
    raise
except BaseException as exc:
    # Show only the snippet's own frames, not this guard's start-up code
    tb = exc.__traceback__
    while tb is not None and os.path.realpath(tb.tb_frame.f_code.co_filename) != SCRIPT:
        tb = tb.tb_next
    traceback.print_exception(type(exc), exc, tb or exc.__traceback__)
    sys.exit(1)
