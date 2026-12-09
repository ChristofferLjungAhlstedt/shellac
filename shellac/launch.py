"""What a start of ``shellac`` asks for, and what it opens (Terminator-compatible options).

GTK-free. Every start is turned into one ``LaunchRequest`` in the process that was started;
the running Shellac (the first process; GApplication forwards later starts to it) gets it as
JSON and decides with ``plan_launch`` what to open. Like Terminator, each start opens a new
window in the folder it was started from, which is how a desktop's "Open Terminal Here" and
"run this in a terminal" (``-e``) work: KDE sets the new process's working directory and adds
``-e COMMAND`` (see the ``X-TerminalArg*`` keys in ``desktop.py``).
"""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict, dataclass, field
from typing import Literal

from .file_actions import hold_open


@dataclass(frozen=True)
class LaunchRequest:
    cwd: str = ""  # where shellac was started (the caller's working directory)
    directory: str | None = None  # --working-directory, absolute
    command: tuple[str, ...] = ()  # -x / -e with several words: run as is, no shell
    shell_command: str | None = None  # -e with one word: run through the shell (pipes, quotes)
    title: str | None = None  # -T: a fixed window title
    hold: bool = False  # -H: keep the pane open after the command ends
    new_tab: bool = False  # --new-tab: a tab in the open window instead of a new window
    maximise: bool = False
    fullscreen: bool = False
    workspace: str | None = None  # --workspace FOLDER (already resolved and checked)

    @property
    def runs_command(self) -> bool:
        return bool(self.command or self.shell_command)

    @property
    def is_plain(self) -> bool:
        """A start that names nothing to open: the first one may restore the last session."""
        return not (self.runs_command or self.directory or self.workspace or self.new_tab)

    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, text: str) -> LaunchRequest:
        """Never raises: anything unreadable is a plain start."""
        try:
            data = json.loads(text)
        except (ValueError, RecursionError):
            return cls()
        if not isinstance(data, dict):
            return cls()

        def text_or_none(key: str) -> str | None:
            value = data.get(key)
            return value if isinstance(value, str) and value else None

        command = data.get("command")
        if not (isinstance(command, list) and all(isinstance(c, str) for c in command)):
            command = []
        return cls(
            cwd=text_or_none("cwd") or "",
            directory=text_or_none("directory"),
            command=tuple(command),
            shell_command=text_or_none("shell_command"),
            title=text_or_none("title"),
            hold=data.get("hold") is True,
            new_tab=data.get("new_tab") is True,
            maximise=data.get("maximise") is True,
            fullscreen=data.get("fullscreen") is True,
            workspace=text_or_none("workspace"),
        )


def add_launch_arguments(parser: argparse.ArgumentParser) -> None:
    """Terminator's options for what to open (``terminator --help``)."""
    parser.add_argument(
        "-e",
        "--command",
        nargs=argparse.REMAINDER,
        metavar="COMMAND",
        help="run COMMAND instead of a shell; one word goes through the shell, several are "
        "run as they are (like -x). Everything after -e belongs to the command",
    )
    parser.add_argument(
        "-x",
        "--execute",
        nargs=argparse.REMAINDER,
        metavar="COMMAND",
        help="run the rest of the command line as a command, instead of a shell",
    )
    parser.add_argument(
        "--working-directory", metavar="DIR", help="start in DIR instead of the current folder"
    )
    parser.add_argument("-T", "--title", help="a fixed title for the window")
    parser.add_argument(
        "-H", "--hold", action="store_true", help="keep the terminal open after the command ends"
    )
    parser.add_argument(
        "--new-tab", action="store_true", help="open a tab in the open window, not a new window"
    )
    parser.add_argument("-m", "--maximise", action="store_true", help="maximize the window")
    parser.add_argument(
        "-f", "--fullscreen", action="store_true", help="make the window fullscreen"
    )


def request_from_args(
    args: argparse.Namespace, cwd: str, workspace: str | None = None
) -> tuple[LaunchRequest | None, str | None]:
    """The request for parsed ``args``, as (request, None) or (None, error message)."""
    directory = None
    if args.working_directory:
        directory = os.path.normpath(os.path.join(cwd, os.path.expanduser(args.working_directory)))
        if not os.path.isdir(directory):
            return None, f"--working-directory {args.working_directory}: not a folder"
    words: list[str] = []
    shell_command = None
    if args.execute is not None:
        words = list(args.execute)
        if not words:
            return None, "-x needs a command"
    elif args.command is not None:
        if not args.command:
            return None, "-e needs a command"
        if len(args.command) == 1:
            shell_command = args.command[0]
        else:
            words = list(args.command)
    return (
        LaunchRequest(
            cwd=cwd,
            directory=directory,
            command=tuple(words),
            shell_command=shell_command,
            title=args.title or None,
            hold=args.hold,
            new_tab=args.new_tab,
            maximise=args.maximise,
            fullscreen=args.fullscreen,
            workspace=workspace,
        ),
        None,
    )


def child_argv(request: LaunchRequest, shell: str) -> list[str] | None:
    """What the first pane runs: None for the user's shell."""
    if request.shell_command:
        return [shell, "-c", request.shell_command]
    if request.command:
        return list(request.command)
    return None


@dataclass(frozen=True)
class LaunchPlan:
    kind: Literal["restore", "window", "tab"]
    cwd: str | None = None  # where the new tab starts
    argv: list[str] | None = field(default=None)  # what it runs; None: the shell


def plan_launch(request: LaunchRequest, *, has_window: bool, shell: str, home: str) -> LaunchPlan:
    """What a start opens.

    The first start with nothing asked for restores the last session, when it was started
    from the home folder (the menu, a shortcut) or "/": a start from any other folder is an
    "Open Terminal Here" and gets a window there. Later starts open a new window (or, with
    ``--new-tab``, a tab), in the folder they were started from.
    """
    folder = request.directory or request.cwd or home
    started_at_home = os.path.normpath(folder) in (os.path.normpath(home), "/")
    if not has_window and request.is_plain and started_at_home:
        return LaunchPlan("restore")
    argv = child_argv(request, shell)
    if argv is not None and request.hold:
        argv = hold_open(argv)
    kind: Literal["window", "tab"] = "tab" if request.new_tab and has_window else "window"
    return LaunchPlan(kind, cwd=folder, argv=argv)
