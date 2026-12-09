"""Helpers for sending commands from the sidebar into panes (section 8.5, FR-32).

GTK-free so the safety rules (quoting, idle detection) are unit tested.
"""

from __future__ import annotations

import os
import shlex
import shutil
from collections.abc import Mapping

# Tried when neither the config nor $VISUAL / $EDITOR names an editor.
FALLBACK_EDITORS = ("nano", "vim", "vi")


def typable(path: str) -> bool:
    """Whether ``path`` can be typed into a shell's line editor.

    Quoting protects a path from the shell, not from the line editor that receives the
    keystrokes first: a name with a hidden Ctrl+U, Ctrl+C or Escape in it would edit or run the
    command line. Newlines are allowed (inside quotes the shell just continues the line); other
    C0 and C1 control characters and DEL are not.
    """
    return not any((ord(c) < 0x20 and c != "\n") or 0x7F <= ord(c) <= 0x9F for c in path)


# Focus reports ("ESC[I" / "ESC[O") are sent when a program turned them on; they are not typing.
_FOCUS_REPORTS = ("\x1b[I", "\x1b[O")


def input_pending(pending: bool, sent: str) -> bool:
    """Whether the command line holds something typed, after ``sent`` went to the shell.

    Opening a folder from the sidebar types ``cd`` and Enter into the shell: with something
    already on the line ("sudo rm -rf / " typed but not run) that would be run along with it.
    Everything after the last Enter (CR or LF) or Ctrl+C counts as typed, so this errs on the
    safe side: text typed and deleted again, or a command recalled with the arrow keys, still
    counts until Enter or Ctrl+C. A bracketed paste ends in "ESC[201~", so a pasted newline
    (which the shell does not run) leaves the line pending, as it should.
    """
    for report in _FOCUS_REPORTS:
        sent = sent.replace(report, "")
    cut = max(sent.rfind("\r"), sent.rfind("\n"), sent.rfind("\x03"))
    if cut >= 0:
        return bool(sent[cut + 1 :])
    return pending or bool(sent)


def cd_command(path: str) -> str:
    """A ``cd`` line for the shell, safely quoted. ``--`` guards paths starting with ``-``."""
    return f"cd -- {shlex.quote(path)}\n"


def path_text(path: str) -> str:
    """A path ready to be typed into a command line: quoted, with a trailing space."""
    return f"{shlex.quote(path)} "


def editor_argv(
    path: str,
    configured: str = "",
    env: Mapping[str, str] | None = None,
) -> list[str] | None:
    """Command that opens ``path`` in the user's editor, or None if none is installed.

    Order: the ``[sidebar] editor`` setting, ``$VISUAL``, ``$EDITOR``, then nano/vim/vi.
    The setting may include arguments (``code -w``).
    """
    env = os.environ if env is None else env
    search_path = env.get("PATH")  # look programs up where the editor will run
    for candidate in (configured, env.get("VISUAL", ""), env.get("EDITOR", "")):
        if not candidate.strip():
            continue
        try:
            parts = shlex.split(candidate)
        except ValueError:
            continue  # unbalanced quotes: ignore and try the next source
        if parts and shutil.which(parts[0], path=search_path):
            return [*parts, path]
    for name in FALLBACK_EDITORS:
        found = shutil.which(name, path=search_path)
        if found:
            return [found, path]
    return None


def foreground_pgid(pty_fd: int) -> int | None:
    try:
        return os.tcgetpgrp(pty_fd)
    except OSError:
        return None


def is_shell_idle(pty_fd: int, shell_pid: int | None) -> bool:
    """Is the shell itself, not a command it started, in the foreground of the terminal?

    The shell leads its own process group, so when it sits at a prompt the terminal's
    foreground group is the shell's pid. While a command runs the group is that
    command's. This is a heuristic: it cannot see a half-typed line or a nested shell
    (which looks idle), and a ``cd`` is then simply typed into that shell.
    """
    if shell_pid is None:
        return False
    return foreground_pgid(pty_fd) == shell_pid


def is_command_running(pty_fd: int, shell_pid: int | None) -> bool:
    """Is a command, not the shell's prompt, in the foreground of the terminal?

    The opposite of ``is_shell_idle`` except when it cannot tell (no shell, or the terminal
    cannot be queried): then it says no, so closing is never blocked by a guess. The same
    limits apply: a shell started inside the pane looks like the pane's own shell at a
    prompt, so it counts as idle, and a half-typed line is not seen. ``ssh`` is a command and
    counts as running.
    """
    if shell_pid is None:
        return False
    pgid = foreground_pgid(pty_fd)
    return pgid is not None and pgid != shell_pid


def foreground_name(pty_fd: int) -> str | None:
    """Name of the foreground process (for a "pane is busy" message)."""
    pgid = foreground_pgid(pty_fd)
    if pgid is None:
        return None
    try:
        with open(f"/proc/{pgid}/comm") as handle:
            return handle.read().strip() or None
    except OSError:
        return None
