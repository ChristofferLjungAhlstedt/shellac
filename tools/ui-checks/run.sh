#!/usr/bin/env bash
# Run a GUI check script in a throwaway display with a scratch HOME and config.
# Usage: tools/ui-checks/run.sh tools/ui-checks/settings_window.py
# Needs dbus-run-session and one of:
#   - xvfb-run (X11): full support, plus xdotool for key presses and ImageMagick (import) for
#     screenshots;
#   - kwin_wayland (headless --virtual): used when xvfb-run is missing. Scripts that press keys
#     with xdotool cannot do that on Wayland, and screenshots are skipped.
# Python: $PYTHON, else the first of python3, python3.12 whose GTK bindings load.
# Screenshots go to $SHOTDIR.
set -euo pipefail
script=$(realpath "$1")
root=$(cd "$(dirname "$0")/../.." && pwd)
run=$(mktemp -d)
mkdir -p "$run/home" "$run/cfg" "$run/state" "$run/shots" "$run/bin"
export SHOTDIR="$run/shots" HOME="$run/home" XDG_CONFIG_HOME="$run/cfg" XDG_STATE_HOME="$run/state"
export SHELL=/bin/bash GSK_RENDERER=cairo NO_AT_BRIDGE=1 GTK_A11Y=none PYTHONPATH="$root"

python=${PYTHON:-}
if [[ -z $python ]]; then
  for candidate in python3 python3.12; do
    if "$candidate" -c 'import gi; gi.require_version("Gtk", "4.0"); gi.require_version("Vte", "3.91"); from gi.repository import Gtk, Vte' 2>/dev/null; then
      python=$candidate
      break
    fi
  done
fi
if [[ -z $python ]]; then
  echo "no Python with GTK 4 and VTE bindings found (set PYTHON=...)" >&2
  exit 1
fi

# Without ImageMagick (or on Wayland) shot() calls a stub, so the checks still run.
skip_shots() {
  printf '#!/bin/sh\nexit 0\n' > "$run/bin/import"
  chmod +x "$run/bin/import"
  export PATH="$run/bin:$PATH"
  echo "screenshots skipped: $1"
}

# Start from the scratch home, like a launch from the menu: a start from any other folder is an
# "Open Terminal Here" and opens a window there instead of restoring the session (launch.py).
cd "$HOME"
filter() { grep -v "^$\|EGL\|dbus\|CRITICAL\|libpng error\|qt\.qpa\.services" || true; }
if command -v xvfb-run >/dev/null; then
  command -v import >/dev/null || skip_shots "ImageMagick (import) is not installed"
  export GDK_BACKEND=x11
  dbus-run-session -- xvfb-run -a -s "-screen 0 1280x800x24" "$python" "$script" 2>&1 | filter
elif command -v kwin_wayland >/dev/null; then
  skip_shots "headless kwin_wayland (no X server)"
  export GDK_BACKEND=wayland
  unset DISPLAY
  socket="shellac-check-$$"
  # Capture to a file: piping kwin's output straight into grep can keep the run from ending.
  dbus-run-session -- kwin_wayland --virtual --no-lockscreen --socket "$socket" \
    --width 1280 --height 800 \
    --exit-with-session "env WAYLAND_DISPLAY=$socket $python $script" >"$run/log" 2>&1 || true
  filter <"$run/log"
else
  echo "need xvfb-run or kwin_wayland to run GUI checks headless" >&2
  exit 1
fi
echo "screenshots: $SHOTDIR"
