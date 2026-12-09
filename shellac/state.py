"""Remembered UI state, kept apart from the user's config (FR-24).

The config file is the user's to edit; the app must never rewrite it. What the user
changes by clicking (sidebar visibility and width, a theme picked with the cycle-theme
key) is stored here instead, in
``$XDG_STATE_HOME/shellac/state.json``. Values in this file win over the config's
``[sidebar] visible`` / ``width``, which act as the defaults for a first launch.

GTK-free. Reading never raises; a missing or damaged file just means "no state".
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

from . import APP_NAME
from .session import SessionState, session_from_data, session_to_data
from .workspace import MAX_RECENT, MAX_TRUSTED

log = logging.getLogger(__name__)

MIN_WIDTH = 100
MAX_WIDTH = 1000


MIN_WINDOW_WIDTH, MAX_WINDOW_SIDE = 200, 10_000
MIN_WINDOW_HEIGHT = 150
MAX_WINDOWS = 16  # windows kept in the session


@dataclass
class UiState:
    sidebar_visible: bool | None = None  # None: never saved, use the config default
    sidebar_width: int | None = None
    window_width: int | None = None  # size of the window when it is not maximized
    window_height: int | None = None
    window_maximized: bool | None = None
    theme: str | None = None  # a theme picked at runtime (Ctrl+Shift+P), None: use the config
    theme_basis: str | None = None  # the config's theme settings when it was picked
    # Tabs and layouts to reopen, one entry per window (see session.py).
    windows: list[SessionState] = field(default_factory=list)
    # workspace folder -> fingerprint of the commands you chose to always run (workspace.py)
    trusted_workspaces: dict[str, str] = field(default_factory=dict)
    recent_workspaces: list[str] = field(default_factory=list)  # folders, most recent first


def state_path() -> Path:
    base = os.environ.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(base) / APP_NAME / "state.json"


def load_state(path: Path | None = None) -> UiState:
    path = path or state_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):  # nesting too deep
        return UiState()
    if not isinstance(data, dict):
        return UiState()
    sidebar = data.get("sidebar")
    window = data.get("window")
    appearance = data.get("appearance")
    appearance = appearance if isinstance(appearance, dict) else {}
    sidebar = sidebar if isinstance(sidebar, dict) else {}
    window = window if isinstance(window, dict) else {}

    visible = sidebar.get("visible")
    maximized = window.get("maximized")
    return UiState(
        sidebar_visible=visible if isinstance(visible, bool) else None,
        sidebar_width=_bounded_int(sidebar.get("width"), MIN_WIDTH, MAX_WIDTH),
        window_width=_bounded_int(window.get("width"), MIN_WINDOW_WIDTH, MAX_WINDOW_SIDE),
        window_height=_bounded_int(window.get("height"), MIN_WINDOW_HEIGHT, MAX_WINDOW_SIDE),
        window_maximized=maximized if isinstance(maximized, bool) else None,
        theme=_text(appearance.get("theme")),
        theme_basis=_text(appearance.get("theme_basis")),
        windows=_windows(data),
        trusted_workspaces=_trusted(data.get("trusted_workspaces")),
        recent_workspaces=_recent(data.get("recent_workspaces")),
    )


def _windows(data: dict[str, object]) -> list[SessionState]:
    raw = data.get("windows")
    if not isinstance(raw, list):
        raw = [data.get("session")]  # written by 0.1.0 development builds: one window
    sessions = [session_from_data(item) for item in raw[:MAX_WINDOWS]]
    return [session for session in sessions if session is not None]


def _recent(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    found: list[str] = []
    for item in value:
        if isinstance(item, str) and item and item not in found:
            found.append(item)
    return found[:MAX_RECENT]


def _trusted(value: object) -> dict[str, str]:
    if not isinstance(value, dict):
        return {}
    entries = {
        key: known
        for key, known in value.items()
        if isinstance(key, str) and key and isinstance(known, str) and len(known) == 64
    }
    return dict(list(entries.items())[-MAX_TRUSTED:])


def _text(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def _bounded_int(value: object, low: int, high: int) -> int | None:
    if not isinstance(value, int) or isinstance(value, bool) or not low <= value <= high:
        return None
    return value


def save_state(state: UiState, path: Path | None = None) -> bool:
    """Write the state atomically. Returns False (and logs) if it could not be saved."""
    path = path or state_path()
    sidebar: dict[str, object] = {}
    if state.sidebar_visible is not None:
        sidebar["visible"] = state.sidebar_visible
    if state.sidebar_width is not None:
        sidebar["width"] = state.sidebar_width
    window: dict[str, object] = {}
    for key, value in (
        ("width", state.window_width),
        ("height", state.window_height),
        ("maximized", state.window_maximized),
    ):
        if value is not None:
            window[key] = value
    document: dict[str, object] = {"sidebar": sidebar}
    if window:
        document["window"] = window
    if state.theme is not None:
        document["appearance"] = {"theme": state.theme, "theme_basis": state.theme_basis or ""}
    if state.windows:
        document["windows"] = [session_to_data(s) for s in state.windows[:MAX_WINDOWS]]
    if state.trusted_workspaces:
        document["trusted_workspaces"] = state.trusted_workspaces
    if state.recent_workspaces:
        document["recent_workspaces"] = state.recent_workspaces[:MAX_RECENT]
    temporary = path.with_suffix(".json.tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, path)
    except OSError as exc:
        log.warning("cannot save state to %s: %s", path, exc.strerror)
        return False
    return True
