"""Opening a folder from the sidebar types `cd -- '<folder>'` and Enter into the pane's shell.
It must never be added to a half-typed command ("sudo rm -rf / " then a double-click would run
both): with anything on the command line it is refused, after Enter or Ctrl+C it works.

Run with: tools/ui-checks/run.sh tools/ui-checks/sidebar_cd.py
The "half-typed" command is `touch DANGER`: if it ever runs, the DANGER file appears.
"""

import os
import subprocess
import sys

from gi.repository import GLib

from shellac.application import Application

SHOT = os.environ["SHOTDIR"]
HOME = os.environ["HOME"]
TARGET = f"{HOME}/target"
DANGER = f"{HOME}/DANGER"
fails: list[str] = []
os.makedirs(TARGET, exist_ok=True)

app = Application()
app.hold()


def check(label, ok, detail=""):
    print(("CHECK PASS " if ok else "CHECK FAIL ") + label + (f" [{detail}]" if detail else ""),
          flush=True)
    if not ok:
        fails.append(label)


def win():
    return app._main_windows()[0]


def pane():
    return win()._focused_pane()


def cwd():
    return os.path.realpath(pane().current_directory() or "")


toasts: list[str] = []


def toast_text():
    return toasts[-1] if toasts else ""


def a1():
    original = win().show_toast
    win().show_toast = lambda message, **kw: (toasts.append(message), original(message, **kw))
    check("a fresh prompt has nothing pending", not pane().has_pending_input())
    # Typed but not run, as if from the keyboard (feed_child goes through the same signal).
    pane().send_text(f"touch {DANGER}")
    check("typing is noticed", pane().has_pending_input())
    win()._activate_directory(TARGET)


def a2():
    check("the cd is refused while something is typed", cwd() != os.path.realpath(TARGET), cwd())
    check("the half-typed command did not run", not os.path.exists(DANGER))
    check("and the user is told why", "Ctrl+C" in toast_text(), toast_text())
    subprocess.run(["import", "-window", "root", f"{SHOT}/sidebar_cd_refused.png"], check=False)
    pane().send_text("\x03")  # Ctrl+C clears the line
    check("Ctrl+C clears it", not pane().has_pending_input())


def a3():
    win()._activate_directory(TARGET)


def a4():
    check("after Ctrl+C the cd works", cwd() == os.path.realpath(TARGET), cwd())
    check("still nothing dangerous ran", not os.path.exists(DANGER))
    check("and nothing is pending after the cd", not pane().has_pending_input())


STEPS = [(a1, 600), (a2, 800), (a3, 1500), (a4, 300)]
idx = [0]


def run():
    if idx[0] >= len(STEPS):
        app.release()
        GLib.idle_add(app.quit)
        return False
    fn, delay = STEPS[idx[0]]
    idx[0] += 1
    try:
        fn()
    except Exception:
        import traceback

        traceback.print_exc()
        fails.append(fn.__name__)
    GLib.timeout_add(delay, run)
    return False


GLib.timeout_add(2500, run)
app.run([sys.argv[0]])
print("RESULT", "ALL PASSED" if not fails else fails, flush=True)
