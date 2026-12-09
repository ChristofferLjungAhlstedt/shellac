import json
from pathlib import Path

from shellac.state import UiState, load_state, save_state, state_path
from shellac.workspace import MAX_RECENT


def test_missing_file_means_no_state(tmp_path: Path):
    assert load_state(tmp_path / "nope.json") == UiState()


def test_round_trip(tmp_path: Path):
    path = tmp_path / "sub" / "state.json"
    assert save_state(UiState(sidebar_visible=False, sidebar_width=333), path)
    assert load_state(path) == UiState(sidebar_visible=False, sidebar_width=333)


def test_partial_state_keeps_the_unset_value_unset(tmp_path: Path):
    path = tmp_path / "state.json"
    save_state(UiState(sidebar_visible=True), path)
    assert load_state(path) == UiState(sidebar_visible=True, sidebar_width=None)


def test_damaged_or_wrong_typed_files_never_raise(tmp_path: Path):
    path = tmp_path / "state.json"
    for text in [
        "",
        "{",
        "[]",
        "null",
        '{"sidebar": 5}',
        '{"sidebar": {"visible": "yes", "width": "wide"}}',
    ]:
        path.write_text(text)
        assert load_state(path) == UiState(), text


def test_out_of_range_and_boolean_widths_are_ignored(tmp_path: Path):
    path = tmp_path / "state.json"
    for width in (5, 99999, True, 12.5):
        path.write_text(json.dumps({"sidebar": {"width": width}}))
        assert load_state(path).sidebar_width is None, width


def test_save_failure_is_reported_not_raised(tmp_path: Path):
    blocker = tmp_path / "file"
    blocker.write_text("")
    assert save_state(UiState(sidebar_visible=True), blocker / "state.json") is False


def test_state_path_honours_xdg_state_home(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    assert state_path() == tmp_path / "shellac" / "state.json"


def test_save_leaves_no_temporary_file_behind(tmp_path: Path):
    path = tmp_path / "state.json"
    save_state(UiState(sidebar_width=250), path)
    assert [p.name for p in tmp_path.iterdir()] == ["state.json"]


def test_window_state_round_trip_and_validation(tmp_path: Path):
    path = tmp_path / "state.json"
    state = UiState(window_width=1200, window_height=700, window_maximized=False)
    assert save_state(state, path)
    assert load_state(path) == state
    path.write_text(json.dumps({"window": {"width": 50, "height": "tall", "maximized": 1}}))
    assert load_state(path) == UiState()
    path.write_text(json.dumps({"window": 3, "sidebar": {"visible": True}}))
    assert load_state(path) == UiState(sidebar_visible=True)


def test_theme_choice_round_trips_and_bad_values_are_ignored(tmp_path: Path):
    path = tmp_path / "state.json"
    assert save_state(UiState(theme="nord", theme_basis="a|b|c|False"), path)
    loaded = load_state(path)
    assert (loaded.theme, loaded.theme_basis) == ("nord", "a|b|c|False")

    path.write_text(json.dumps({"appearance": {"theme": 5, "theme_basis": ["x"]}}))
    loaded = load_state(path)
    assert (loaded.theme, loaded.theme_basis) == (None, None)

    assert save_state(UiState(), path)
    assert "appearance" not in json.loads(path.read_text())


def test_trusted_workspaces_round_trip(tmp_path: Path):
    path = tmp_path / "state.json"
    trusted = {"/home/me/a": "a" * 64, "/home/me/b": "b" * 64}
    assert save_state(UiState(trusted_workspaces=trusted), path)
    assert load_state(path).trusted_workspaces == trusted


def test_damaged_trusted_workspaces_are_dropped(tmp_path: Path):
    path = tmp_path / "state.json"
    path.write_text(
        json.dumps(
            {"trusted_workspaces": {"/ok": "c" * 64, "/short": "abc", "": "d" * 64, "/n": 5}}
        )
    )
    assert load_state(path).trusted_workspaces == {"/ok": "c" * 64}
    path.write_text(json.dumps({"trusted_workspaces": ["nope"]}))
    assert load_state(path).trusted_workspaces == {}


def test_recent_workspaces_round_trip_are_validated_and_capped(tmp_path: Path):
    path = tmp_path / "state.json"
    assert save_state(UiState(recent_workspaces=["/p", "/q"]), path)
    assert load_state(path).recent_workspaces == ["/p", "/q"]

    path.write_text(json.dumps({"recent_workspaces": ["/a", 3, "/a", "", "/b"]}))
    assert load_state(path).recent_workspaces == ["/a", "/b"]
    path.write_text(json.dumps({"recent_workspaces": {"/a": 1}}))
    assert load_state(path) == UiState()

    many = [f"/r{n}" for n in range(MAX_RECENT + 5)]
    assert save_state(UiState(recent_workspaces=many), path)
    assert load_state(path).recent_workspaces == many[:MAX_RECENT]


def test_deeply_nested_state_is_ignored_not_raised(tmp_path: Path):
    path = tmp_path / "state.json"
    path.write_text("[" * 100_000 + "]" * 100_000)
    assert load_state(path) == UiState()
