import argparse
from pathlib import Path

import pytest

from shellac.file_actions import hold_open
from shellac.launch import (
    LaunchPlan,
    LaunchRequest,
    add_launch_arguments,
    child_argv,
    plan_launch,
    request_from_args,
)

HOME = "/home/me"
SHELL = "/bin/zsh"


def parse(*argv: str, cwd: str = HOME) -> LaunchRequest:
    parser = argparse.ArgumentParser()
    add_launch_arguments(parser)
    request, problem = request_from_args(parser.parse_args(list(argv)), cwd)
    assert problem is None and request is not None, problem
    return request


def problem_for(*argv: str, cwd: str = HOME) -> str | None:
    parser = argparse.ArgumentParser()
    add_launch_arguments(parser)
    return request_from_args(parser.parse_args(list(argv)), cwd)[1]


def test_e_with_one_word_runs_through_the_shell():
    # KDE: Exec=htop with Terminal=true -> `shellac -e htop`; a quoted string keeps pipes working.
    assert child_argv(parse("-e", "htop"), SHELL) == [SHELL, "-c", "htop"]
    assert child_argv(parse("-e", "ls | less"), SHELL) == [SHELL, "-c", "ls | less"]


def test_e_with_several_words_and_x_run_as_is():
    # KDE splits `-e vim '/a b'` into words; no shell, so the path is not split again.
    assert child_argv(parse("-e", "vim", "/a b"), SHELL) == ["vim", "/a b"]
    assert child_argv(parse("-x", "vim", "/a b"), SHELL) == ["vim", "/a b"]
    # Everything after -e/-x belongs to the command, even what looks like an option.
    assert child_argv(parse("-x", "ls", "-T", "x"), SHELL) == ["ls", "-T", "x"]


def test_no_command_means_the_shell():
    assert child_argv(parse(), SHELL) is None


def test_empty_commands_are_errors():
    assert problem_for("-e") == "-e needs a command"
    assert problem_for("-x") == "-x needs a command"


def test_working_directory_is_resolved_against_the_callers_folder(tmp_path: Path):
    (tmp_path / "sub").mkdir()
    assert parse("--working-directory", "sub", cwd=str(tmp_path)).directory == str(tmp_path / "sub")
    assert "not a folder" in (problem_for("--working-directory", "nope", cwd=str(tmp_path)) or "")


def test_terminator_flags():
    request = parse("-T", "Logs", "-H", "--new-tab", "-m", "-f", "-x", "tail", "-f", "log")
    assert (request.title, request.hold, request.new_tab, request.maximise, request.fullscreen) == (
        "Logs",
        True,
        True,
        True,
        True,
    )
    assert request.command == ("tail", "-f", "log")


def test_json_round_trip_and_bad_input_is_a_plain_start():
    request = parse("-T", "x", "-e", "vim", "a", cwd="/tmp")
    assert LaunchRequest.from_json(request.to_json()) == request
    for bad in ("", "[1]", "{", '{"command": [1, 2], "hold": "yes", "cwd": 5}', "[" * 100_000):
        assert LaunchRequest.from_json(bad).is_plain, bad


def plan(request: LaunchRequest, has_window: bool) -> LaunchPlan:
    return plan_launch(request, has_window=has_window, shell=SHELL, home=HOME)


@pytest.mark.parametrize("cwd", [HOME, HOME + "/", "/", ""])
def test_first_plain_start_from_home_restores_the_session(cwd: str):
    assert plan(LaunchRequest(cwd=cwd), has_window=False) == LaunchPlan("restore")


def test_first_start_from_another_folder_is_open_terminal_here():
    # Dolphin's "Open Terminal Here" starts the terminal in that folder, with no options.
    assert plan(LaunchRequest(cwd="/srv/app"), has_window=False) == LaunchPlan(
        "window", cwd="/srv/app"
    )


def test_later_starts_open_a_new_window_in_their_folder_like_terminator():
    assert plan(LaunchRequest(cwd=HOME), has_window=True) == LaunchPlan("window", cwd=HOME)
    assert plan(LaunchRequest(cwd="/srv/app"), has_window=True).cwd == "/srv/app"


def test_new_tab_goes_into_the_open_window_and_directory_wins_over_cwd():
    request = LaunchRequest(cwd=HOME, directory="/srv/app", new_tab=True)
    assert plan(request, has_window=True) == LaunchPlan("tab", cwd="/srv/app")
    assert plan(request, has_window=False).kind == "window"  # no window to add a tab to


def test_a_command_never_restores_and_hold_wraps_it():
    request = LaunchRequest(cwd=HOME, command=("make",), hold=True)
    result = plan(request, has_window=False)
    assert result.kind == "window" and result.argv == hold_open(["make"])
    assert plan(LaunchRequest(cwd=HOME, hold=True), has_window=False).kind == "restore"
