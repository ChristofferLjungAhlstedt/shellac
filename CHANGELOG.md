# Changelog

All notable changes to Shellac are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). Before 1.0, a minor version may change the config
or workspace format; such changes are listed under **Changed**.

## [Unreleased]

## [0.1.0] - 2026-12-09

The first release.

### Added

- **Splits and tabs.** Nested horizontal and vertical splits, focus by direction, keyboard
  resizing, zooming a pane, and new panes that keep the working directory.
- **File tree sidebar** that follows the focused pane's directory, with git status colors,
  language icons, live updates, filtering, rename, trash and a context menu.
- **Themes.** Five bundled themes, switching with one key, your own themes as TOML files, and
  optional following of the system light/dark setting.
- **Command palette** listing every command and its shortcut, with an editor for shortcuts.
- **Settings window** with a live preview; only the changed lines are written to
  `config.toml`, and your comments stay where they are.
- **Live configuration:** editing `config.toml` or a theme updates every window at once.
- **Search** in the scrollback, **clickable links** and a **right-click menu**.
- **Configurable file actions:** clicking a file can open your editor, run a command, run the
  file, paste its path or open it with the desktop, per extension.
- **Session restore:** windows, tabs, splits and working directories, plus window size and
  sidebar.
- **Usable as the default terminal**, behaving like Terminator: every start opens a new window
  in the folder it was started from, so "Open Terminal Here" and apps that run in a terminal
  work. Terminator's options `-e`, `-x`, `--working-directory`, `-T`, `-H`, `--new-tab`, `-m`
  and `-f` are supported, and the menu entry tells the desktop how to pass them.
- **New window** (`Ctrl+Shift+I`).
- **Workspaces:** a `.shellac.toml` per project with tabs, splits and start-up commands, set
  up from the current tab in a dialog and opened from the sidebar, the recent-workspaces menu
  (`Ctrl+Alt+W`) or `shellac --workspace FOLDER`. Commands are confirmed before they run, or
  trusted with **Always Run** until they change.
- **Safe closing:** asks before closing a pane, tab or window with a command running.
- **Finished commands:** a tab marker and a desktop notification when a long command ends in
  the background.
- `shellac --install-desktop` adds the menu entry and icon for the current user.

### Known limits

- The "still running" prompt and the finished-command notification watch the program in the
  foreground of each pane, so they do not see background jobs, and cannot tell whether a
  command succeeded.

[Unreleased]: https://github.com/ChristofferLjungAhlstedt/shellac/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/ChristofferLjungAhlstedt/shellac/releases/tag/v0.1.0
