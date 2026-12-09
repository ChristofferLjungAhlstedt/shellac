import tomllib

from shellac.config_edit import (
    apply_setting_changes,
    format_value,
    save_setting_changes,
    write_atomically,
)


def test_format_value():
    assert format_value(True) == "true"
    assert format_value(12.0) == "12.0"
    assert format_value(0.95) == "0.95"
    assert format_value('a"b') == '"a\\"b"'
    assert format_value(["x", "y"]) == '["x", "y"]'


def test_edits_in_place_adds_and_removes_and_keeps_comments():
    text = '# mine\n[appearance]\nfont_size = 11  # big\ntheme = "nord"\n\n[sidebar]\nwidth = 300\n'
    out = apply_setting_changes(
        text,
        {
            ("appearance", "font_size"): 14.0,
            ("appearance", "theme"): None,
            ("appearance", "padding"): 4,
            ("general", "shell"): "/bin/zsh",
        },
    )
    assert out is not None and out.startswith("# mine\n")
    data = tomllib.loads(out)
    assert data["appearance"] == {"font_size": 14.0, "padding": 4}
    assert data["sidebar"] == {"width": 300}
    assert data["general"] == {"shell": "/bin/zsh"}
    assert out.index("padding") < out.index("[sidebar]")


def test_multiline_arrays_are_replaced_whole():
    text = '[sidebar]\nalways_show = [\n  ".a",\n  ".b",\n]\nindent = 8\n'
    out = apply_setting_changes(text, {("sidebar", "always_show"): [".c"]})
    assert tomllib.loads(out)["sidebar"] == {"always_show": [".c"], "indent": 8}


def test_inline_table_is_refused():
    assert (
        apply_setting_changes("appearance = { theme = 'x' }\n", {("appearance", "padding"): 1})
        is None
    )


def test_save_creates_file(tmp_path):
    path = tmp_path / "d" / "config.toml"
    assert save_setting_changes(path, {("tabs", "autohide"): False}) is None
    assert tomllib.loads(path.read_text()) == {"tabs": {"autohide": False}}


def test_a_table_left_empty_is_removed():
    text = '# top\n[appearance]\ntheme = "nord"\n\n[sidebar]\nwidth = 300\n'
    out = apply_setting_changes(text, {("appearance", "theme"): None})
    assert out == "# top\n\n[sidebar]\nwidth = 300\n"
    assert apply_setting_changes("[tabs]\nautohide = false\n", {("tabs", "autohide"): None}) == ""


def test_saving_into_a_file_that_is_not_utf8_reports_instead_of_raising(tmp_path):
    path = tmp_path / "config.toml"
    original = b'theme = "Ros\xe9"\n'
    path.write_bytes(original)
    error = save_setting_changes(path, {("tabs", "autohide"): False})
    assert error is not None and "UTF-8" in error
    assert path.read_bytes() == original


def test_saving_follows_a_symlinked_config_and_keeps_it_linked(tmp_path):
    dotfiles = tmp_path / "dotfiles"
    dotfiles.mkdir()
    real = dotfiles / "config.toml"
    real.write_text("[tabs]\nautohide = true\n")
    real.chmod(0o600)
    link = tmp_path / "cfg" / "config.toml"
    link.parent.mkdir()
    link.symlink_to(real)

    assert save_setting_changes(link, {("tabs", "autohide"): False}) is None
    assert link.is_symlink() and link.resolve() == real
    assert tomllib.loads(real.read_text()) == {"tabs": {"autohide": False}}
    assert real.stat().st_mode & 0o777 == 0o600
    assert sorted(p.name for p in dotfiles.iterdir()) == ["config.toml"]  # no .tmp left behind


def test_write_atomically_creates_a_new_file_and_its_folder(tmp_path):
    path = tmp_path / "new" / "config.toml"
    write_atomically(path, "x = 1\n")
    assert path.read_text() == "x = 1\n"


def test_string_values_round_trip_through_toml_including_emoji_and_controls():
    for value in ("echo 😀 {path}", 'a"b\\c', "tab\there\nnl\x7f\x01", "ünïcode"):
        assert tomllib.loads(f"k = {format_value(value)}")["k"] == value, repr(value)
    assert tomllib.loads(f"k = {format_value(['x😀', 'y'])}")["k"] == ["x😀", "y"]


def test_saving_a_setting_with_an_emoji_works(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text("[sidebar]\n")
    assert save_setting_changes(path, {("sidebar", "file_command"): "echo 😀 {path}"}) is None
    assert tomllib.loads(path.read_text())["sidebar"]["file_command"] == "echo 😀 {path}"
