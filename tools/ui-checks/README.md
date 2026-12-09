# GUI checks

Scripted checks that drive the real windows under a virtual display (Xvfb): they press keys with
`xdotool`, call widget methods, assert on the application state and take screenshots. They are
not part of `pytest` because they need a display stack. Without `xvfb-run`, `run.sh` uses a
headless `kwin_wayland` instead, with no screenshots or `xdotool` key presses (so
`settings_window.py` and `palette_draft.py` need Xvfb).

    tools/ui-checks/run.sh tools/ui-checks/settings_window.py

Each script prints `CHECK PASS` / `CHECK FAIL` lines and ends with `RESULT ALL PASSED` or a list
of failures. `settings_window.py` covers the settings window (draft, Save, Cancel, Reset, live
preview, theme following); `palette_draft.py` covers the command palette's shortcut editor.
`session_restore.py` covers session restore: it builds tabs and splits, quits, then starts new
processes on the same state directory to see what comes back (and that a cleared session starts
fresh). `confirm_close.py` covers the "still running" confirmation for panes, tabs and the window,
using a real `sleep` in a pane; `finished_command.py` covers the tab marker and the desktop
notification for a command that ends (notifications are captured, not delivered). `workspace.py` covers opening a workspace (with its confirmation), starting and updating one through its dialog and the sidebar
menu, the title bar's recent-workspaces menu, with real commands running in real panes. `launch_workspace.py` covers `shellac --workspace`: a
first launch skips the saved session, and a second process hands its workspace to the
running Shellac, which opens it in a new window. `sidebar_cd.py` covers opening a folder from the sidebar: never typed over a half-typed
command, works after Ctrl+C. `default_terminal.py` covers Shellac as the default terminal: real second starts open
new windows in their folder, `-e`/`-x`/`-H`/`-T`/`--new-tab`/`--working-directory`, New window,
and a session of several windows. Each runs steps on a timer, so a step that needs time to settle (a file reload takes about
250 ms) is given a longer delay. New checks are easiest to write by copying one of these.
