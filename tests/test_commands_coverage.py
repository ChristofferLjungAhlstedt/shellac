import ast
from pathlib import Path

from shellac.commands import COMMANDS, GOTO_TAB_PREFIX
from shellac.keybindings import DEFAULT_KEYBINDINGS


def test_every_command_has_a_default_shortcut_and_the_other_way_round():
    commands = {c.action for c in COMMANDS}
    bindable = {a for a in DEFAULT_KEYBINDINGS if not a.startswith(GOTO_TAB_PREFIX)}
    assert commands == bindable


def test_every_command_is_bound_to_its_window_action():
    """``IMPLEMENTED_ACTIONS`` (application.py) decides which shortcuts are bound. Read from the
    source so this test stays GTK-free; a command missing there would have a dead shortcut."""
    source = (Path(__file__).parent.parent / "shellac" / "application.py").read_text()
    assignment = next(
        node
        for node in ast.parse(source).body
        if isinstance(node, ast.Assign)
        and any(getattr(t, "id", None) == "IMPLEMENTED_ACTIONS" for t in node.targets)
    )
    implemented = {
        node.value
        for node in ast.walk(assignment.value)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    }
    missing = {c.action for c in COMMANDS} - implemented
    assert not missing
