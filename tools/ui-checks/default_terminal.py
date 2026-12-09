"""Shellac as the default terminal, like Terminator: every start opens a new window in the
folder it was started from, Terminator's options (-e, -x, --working-directory, -T, -H,
--new-tab) work, Ctrl+Shift+I opens a window, and the session keeps every window.

Run with: tools/ui-checks/run.sh tools/ui-checks/default_terminal.py
Later starts are real `python -m shellac` processes, as KDE would run them (its "Open Terminal
Here" sets the process's folder; "run in a terminal" adds -e).
"""

import json
import os
import subprocess
import sys
import time

from gi.repository import GLib, Vte

from shellac.application import Application
from shellac.session import PaneState, SessionState, TabState
from shellac.state import UiState, load_state, save_state

SHOT = os.environ["SHOTDIR"]
HOME = os.environ["HOME"]
PROJECT = f"{HOME}/project"
OTHER = f"{HOME}/other"
STATE = os.environ["XDG_STATE_HOME"] + "/shellac/state.json"
fails: list[str] = []
state: dict = {}

for folder in (PROJECT, OTHER):
    os.makedirs(folder, exist_ok=True)
# Two windows saved by the last session: both come back on the first start from home.
save_state(UiState(windows=[
    SessionState((TabState(PaneState(PROJECT)), TabState(PaneState(HOME))), selected=1),
    SessionState((TabState(PaneState(OTHER)),)),
]))

app = Application()
app.hold()


def check(label, ok, detail=""):
    print(("CHECK PASS " if ok else "CHECK FAIL ") + label + (f" [{detail}]" if detail else ""),
          flush=True)
    if not ok:
        fails.append(label)


def windows():
    return app._main_windows()


def tabs(window):
    view = window._tab_view
    return [window._containers[view.get_nth_page(i)] for i in range(view.get_n_pages())]


def real(path):
    return os.path.realpath(path or "")


def first_dir(window):
    panes = tabs(window)[0].panes()
    return real(panes[0].current_directory()) if panes else ""


def text(window):
    panes = tabs(window)[0].panes()
    return panes[0].terminal.get_text_format(Vte.Format.TEXT) or "" if panes else ""


def start(*args, cwd=HOME):
    """A later start of shellac, as its own process: it hands over and exits. Not waited for
    here: the main loop must keep running to answer it; ``finished()`` collects it."""
    state["before"] = set(windows())
    state["proc"] = subprocess.Popen([sys.executable, "-m", "shellac", *args], cwd=cwd,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def finished(timeout=20):
    """Exit code and stderr of the last start. Keeps the main loop running while waiting:
    the started process is talking to this one."""
    proc = state["proc"]
    deadline = time.monotonic() + timeout
    context = GLib.MainContext.default()
    while proc.poll() is None and time.monotonic() < deadline:
        context.iteration(False)
        time.sleep(0.01)
    if proc.poll() is None:
        proc.kill()
        return None, "timed out"
    for _ in range(50):  # let the window it asked for settle
        context.iteration(False)
    return proc.returncode, proc.stderr.read()


def new_windows():
    return [w for w in windows() if w not in state["before"]]


def shot(name):
    subprocess.run(["import", "-window", "root", f"{SHOT}/{name}.png"], check=False)


# -- steps -----------------------------------------------------------------------------------


def a1():
    found = windows()
    check("first start from home restores both saved windows", len(found) == 2, str(len(found)))
    counts = sorted(len(tabs(w)) for w in found)
    check("with their tabs", counts == [1, 2], str(counts))
    accels = app.get_accels_for_action("win.new_window")
    check("Ctrl+Shift+I is New window", {"<Control><Shift>i", "<Shift><Control>i"} & set(accels),
          str(accels))
    # Dolphin's "Open Terminal Here": a start in that folder, no options.
    start(cwd=PROJECT)


def a2():
    code, err = finished()
    check("a later start exits at once", code == 0, f"{code} {err[-200:]}")
    new = new_windows()
    check("it opens a new window", len(new) == 1 and len(windows()) == 3, str(len(windows())))
    if new:
        check("in the folder it was started from", first_dir(new[0]) == real(PROJECT),
              first_dir(new[0]))
        state["dolphin"] = new[0]
    # KDE's "run in a terminal" for an app with Terminal=true, held open; -T fixes the title.
    start("-T", "Fixed title", "-H", "-e", "echo RAN$((6*7)) | tr R W", cwd=OTHER)


def a3():
    finished()
    new = new_windows()
    check("-e opens a window running the command", len(new) == 1, str(len(new)))
    if not new:
        return
    window = new[0]
    state["held"] = window
    check("one word goes through the shell (pipes work)", "WAN42" in text(window),
          text(window)[-120:])
    check("-H keeps it open after the command ends", window in windows())
    check("-T sets a fixed title", window.get_title() == "Fixed title", window.get_title())
    shot("default_terminal_held")
    # --new-tab with --working-directory: a tab in the open window, not a new window.
    state["tab_counts"] = {w: len(tabs(w)) for w in windows()}
    start("--new-tab", "--working-directory", "project")


def a4():
    finished()
    check("--new-tab opens no window", not new_windows(), str(len(new_windows())))
    grown = [w for w in windows() if len(tabs(w)) == state["tab_counts"].get(w, 0) + 1]
    check("but a tab in one window", len(grown) == 1, str(len(grown)))
    if grown:
        last = tabs(grown[0])[-1]
        cwd = real(last.panes()[0].current_directory())
        check("--working-directory is relative to where it was started", cwd == real(PROJECT), cwd)
    # -x without -H: the window closes when the command ends.
    start("-x", "sh", "-c", f"touch {HOME}/RAN_AND_EXITED")


def a5():
    finished()
    check("a command without -H runs", os.path.exists(f"{HOME}/RAN_AND_EXITED"))
    check("and its window closes when it ends", not new_windows(), str(len(new_windows())))
    # Ctrl+Shift+I from the Dolphin window: a new window in its folder.
    state["before"] = set(windows())
    state["dolphin"].activate_action("win.new_window", None)


def a6():
    new = new_windows()
    check("New window opens a window", len(new) == 1, str(len(new)))
    if new:
        check("in the focused pane's folder", first_dir(new[0]) == real(PROJECT), first_dir(new[0]))
        state["extra"] = new[0]
    # Closing a window that is not the last leaves it out of the session; the rest stay.
    count = len(windows())
    state["extra"].close()
    state["expected"] = count - 1


def a7():
    saved = load_state().windows
    check("the session keeps every other open window", len(saved) == state["expected"],
          f"{len(saved)} != {state['expected']}")
    with open(STATE) as handle:
        data = json.load(handle)
    check("stored as a list of windows", isinstance(data.get("windows"), list))
    # Options that cannot work are refused before anything opens.
    # (They exit before contacting the running Shellac, so waiting here is safe.)
    for args, wanted in ((["-e"], "-e needs a command"),
                         (["--working-directory", "nowhere"], "not a folder")):
        done = subprocess.run([sys.executable, "-m", "shellac", *args], cwd=HOME,
                              capture_output=True, text=True, timeout=15)
        check(f"refused: {' '.join(args)}", done.returncode == 2 and wanted in done.stderr,
              f"{done.returncode} {done.stderr.strip()[-120:]}")


STEPS = [(a1, 300), (a2, 2000), (a3, 500), (a4, 3000), (a5, 1500), (a6, 1000), (a7, 300)]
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
