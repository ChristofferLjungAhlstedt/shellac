<h1 align="center">Shellac</h1>

<p align="center">
  A good-looking Linux terminal emulator with fast pane splitting<br>
  and a file tree that follows you around.
</p>

<p align="center">
  <img alt="License: GPL-3.0-or-later" src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-blue">
  <img alt="GTK4 + libadwaita + VTE" src="https://img.shields.io/badge/GTK4-libadwaita-green">
</p>

![Shellac with split panes and the file tree](docs/screenshots/splits-and-sidebar.png)

Shellac is a terminal emulator for Linux, built on GTK4, libadwaita and VTE. It provides
nested pane splits, tabs, a file tree sidebar with git status, a searchable command palette
and live-reloaded TOML configuration, in a native desktop application.

## Features

- **Splits and tabs.** Nest horizontal and vertical splits like Terminator, move focus by
  direction, resize from the keyboard, zoom a single pane, and keep working directories when
  you split.
- **File tree sidebar.** A tree in the style of nvim-tree that follows the directory of the
  focused pane. Git status colors, language icons, live updates, filtering, rename, trash and
  a context menu, all from the keyboard or the mouse.
- **Git aware.** Changed, added, untracked and conflicted files are colored and marked, and
  ignored files are dimmed or hidden. Git runs off the main thread, so the window never stalls.
- **Themes.** Five bundled themes, runtime switching with one key, your own themes as plain
  TOML files, and optional following of the system light/dark setting.
- **Command palette.** A compact window listing every command with its shortcuts, searchable
  and runnable. The pen button makes the shortcuts editable: change one, add a second shortcut
  for the same command, or restore the default. Changes are written to `config.toml`.
- **Settings window.** The common options (theme with live preview, font, opacity, cursor,
  links, shell, sidebar behavior) in one window, opened with `Ctrl+,` or the gear button.
  Appearance changes show instantly as a preview and nothing is saved until you press Save;
  only the lines you changed are written to `config.toml`, and your comments stay where they are.
- **Live configuration.** Edit `config.toml` or a theme and every window updates at once.
  A mistake never breaks a running window.
- **Search and links.** Search the scrollback with highlighting. Click a URL to open it in your
  browser (or switch to Ctrl+click with `link_activation = "ctrl_click"`).
- **Right-click menu.** Copy (when text is selected), paste, select all, open or copy a link,
  split, zoom or close the pane, search, the command palette and settings.
- **Configurable file actions.** Clicking a file can open your editor, run a command, run the
  file, paste its path or open it with the desktop, per extension if you like.
- **Persistent window state.** Window size, sidebar visibility and sidebar width are restored on start.
- **Your default terminal.** Every start opens a new window in the folder it was started
  from, like Terminator, so Dolphin's "Open Terminal Here" and apps that run in a terminal
  work. Terminator's options work too: `-e`, `-x`, `--working-directory`, `-T`, `-H`,
  `--new-tab`. `Ctrl+Shift+I` opens a new window.
- **Session restore.** Reopens your windows, tabs, splits and directories (not running
  programs).
- **Workspaces.** A `.shellac.toml` in a project folder opens your tabs, splits and start-up
  commands from the sidebar's folder menu; "Start a Workspace in This Folder…" sets one up from
  your current tab in a small dialog, and `shellac --workspace ~/proj` opens one from the
  command line. The workspaces button in the title bar (`Ctrl+Alt+W`) lists the ones you used
  recently.
- **Safe closing.** Asks before closing a pane, tab or window while a command is running.
- **Finished commands.** A marker on a background tab, and a desktop notification while the
  window is away, when a long command ends.

<details>
<summary>More screenshots</summary>

The command palette, compact and in edit mode:

![Command palette](docs/screenshots/palette.png) ![Editing shortcuts](docs/screenshots/palette-edit.png)

Scrollback search:

![Search](docs/screenshots/search.png)

A light theme (`one-light`):

![Light theme](docs/screenshots/theme-one-light.png)

</details>

## Install

Shellac needs PyGObject, GTK4, libadwaita and VTE from your distribution (they are not on
PyPI), then installs with pipx.

**1. Install the system packages**

| Distro | Command |
| --- | --- |
| Kubuntu / Ubuntu / Debian | `sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 gir1.2-vte-3.91 librsvg2-common pipx` |
| Fedora | `sudo dnf install python3-gobject gtk4 libadwaita vte291-gtk4 librsvg2 pipx` |
| Arch | `sudo pacman -S python-gobject gtk4 libadwaita vte4 librsvg python-pipx` |

The Debian/Ubuntu line is tested on Kubuntu 26.04. The Fedora and Arch package names come
from those distros' package lists and have not been verified; if one is not found, please
open an issue.

**2. Install Shellac**

The latest release, from [Releases](https://github.com/ChristofferLjungAhlstedt/shellac/releases):

```sh
pipx install --system-site-packages https://github.com/ChristofferLjungAhlstedt/shellac/releases/download/v0.1.0/shellac-0.1.0-py3-none-any.whl
shellac --install-desktop      # adds the launcher and icon for your user, no root needed
```

Or the newest development version, from a clone of this repository:
`pipx install --system-site-packages .` in the clone, then `shellac --install-desktop`.

`--system-site-packages` lets pipx's isolated environment see the distribution's `python3-gi`.
`--install-desktop` is needed because pipx cannot install a menu entry or icon by itself. If
the entry does not show up in your application menu at once, log out and back in.

Then start it from the menu or run `shellac`.

**Make it your default terminal** (KDE Plasma): System Settings → Default Applications →
Terminal emulator → Shellac. Dolphin's "Open Terminal Here", `Ctrl+Alt+T` and apps that run in
a terminal then open Shellac. On other desktops, `xdg-terminal-exec` reads the same menu entry.

### Starting Shellac from the command line

Each start opens a new window; the first start from your home folder restores the last
session instead.

| Command | Opens |
| --- | --- |
| `shellac` | a window in the current folder |
| `shellac --working-directory DIR` | a window in `DIR` |
| `shellac -e "htop"` | a window running `htop` (one word goes through your shell, so pipes work) |
| `shellac -x vim notes.txt` | a window running `vim notes.txt` as it is, without a shell |
| `shellac -H -e make` | the same, kept open after the command ends |
| `shellac -T Logs` | a window with a fixed title |
| `shellac --new-tab` | a tab in the open window instead of a new window |
| `shellac --workspace ~/proj` | the workspace of `~/proj` in a new window |

### Update

Run the install command again with the new release's wheel URL and `--force`, or in a clone:

```sh
git pull
pipx install --system-site-packages --force .
shellac --install-desktop
```

### Uninstall

```sh
shellac --uninstall-desktop
pipx uninstall shellac
```

Your settings live in `~/.config/shellac/` and `~/.local/state/shellac/`; delete those too
for a clean removal.

## Quick start

Everything uses Ctrl+Shift or Ctrl+Alt, so nothing collides with your shell's shortcuts.

| Action | Keys |
| --- | --- |
| Split: new pane below / to the right | `Ctrl+Shift+O` / `Ctrl+Shift+E` |
| Close pane | `Ctrl+Shift+W` |
| Zoom or unzoom the pane | `Ctrl+Shift+Z` |
| Move focus between panes | `Ctrl+Alt+Arrows` |
| Resize the pane | `Ctrl+Shift+Alt+Arrows` |
| New tab / next / previous | `Ctrl+Shift+T` / `Ctrl+PageDown` / `Ctrl+PageUp` |
| New window | `Ctrl+Shift+I` |
| Jump to tab 1 to 9 | `Alt+1` to `Alt+9` |
| Copy / paste / select all | `Ctrl+Shift+C` / `Ctrl+Shift+V` / `Ctrl+Shift+A` |
| Search the scrollback | `Ctrl+Shift+F` |
| Font zoom in / out / reset | `Ctrl+plus` / `Ctrl+minus` / `Ctrl+0` |
| Command palette (all shortcuts, editable) | `Ctrl+Shift+Space` |
| Settings | `Ctrl+,` |
| Recent workspaces | `Ctrl+Alt+W` |
| Cycle theme | `Ctrl+Shift+P` |
| Reload configuration | `Ctrl+Shift+R` |
| Show or hide the sidebar | `Ctrl+Shift+B` |
| Move keyboard focus to the sidebar | `Ctrl+Alt+B` |

Forgot one? Press `Ctrl+Shift+Space`, or click the `>_` button at the right end of the title
bar (its tooltip shows the current shortcut), for the **command palette**: it lists every command with
its shortcuts, filters as you type, and runs the selected command on Enter. It is a small
window you can leave open next to the terminal (the pin button keeps it open after running a
command). The **pen button** switches to edit mode: click a shortcut and press the new keys,
use **+** to give a command a second shortcut, **×** to remove one, or the circular arrow to
restore that command's default. The **Go to tab** row sets the modifier for tabs 1 to 9 at
once: press a modifier plus a digit, such as `Alt+1`. A command with several shortcuts lists
them one per line, and a **Custom** badge marks every command whose shortcut is not the
default (hover it, or the restore arrow, to see what the default is).

Your edits are only a draft until you press **Save**, which writes them into `[keybindings]`
in your config file (nothing else in the file is touched). **Cancel** throws the draft away,
**Reset** puts every default shortcut back into the draft, and leaving with unsaved changes
asks first.

Shortcuts can also be remapped by hand under `[keybindings]` (see
[Configuration](#configuration)).

## The file tree

The sidebar shows the directory of the pane you are working in and follows you as you `cd`.
The pin button locks it to one place. Use the mouse, or press `Ctrl+Alt+B` to move into it:

| Key | Does |
| --- | --- |
| `Up` / `Down` | move |
| `Right` or `l` / `Left` or `h` | expand / collapse (or go to the parent) |
| `Enter` | open the file, or `cd` into the directory |
| `/` | filter by name |
| `H` | toggle hidden files |
| `I` | toggle hiding of git-ignored files |
| `p` | pin or unpin the root |
| `-` or `Backspace` | go to the parent directory |
| `F2` / `Delete` | rename / move to trash |
| `F5` | refresh |
| `Menu` or `Shift+F10` | context menu |
| `Esc` | back to the terminal |

To change the width, drag the divider, or press `Ctrl+Shift+Alt+Left/Right` while the tree
has focus. Git status uses `M` modified, `A` added, `?` untracked, `D` deleted and `!`
conflicted, with the theme's colors; directories show a dot if anything inside has changed.

What a click on a file does is configurable. The default opens `$VISUAL` / `$EDITOR` in a new
split. See [file activation](docs/configuration.md#sidebar-file-activation) for running a
command, running the file, or choosing the action per extension.

## Configuration

Most options can be changed in the settings window (`Ctrl+,`). They live in
`~/.config/shellac/config.toml`, which you can also edit by hand. Every setting has a default,
so the file can be tiny, or missing. A short example:

```toml
[appearance]
theme = "tokyo-night"
font_family = "JetBrainsMono Nerd Font"
font_size = 12
opacity = 0.95

[sidebar]
on_file_activate = "editor_split"   # or: editor_tab, command_split, run, paste_path, ...
file_type_icons = true

[sidebar.open_with]
sh = "bash {path}"

[keybindings]
split_right = "<Ctrl><Shift>d"
```

Saving the file applies the change straight away. The full list of settings, the theme
format and the live-reload rules are in the **[configuration reference](docs/configuration.md)**.

### Themes

Bundled: `catppuccin-mocha` (default), `tokyo-night`, `gruvbox-dark`, `nord` and `one-light`.
Press `Ctrl+Shift+P` to cycle through them. To make your own, put a `.toml` file in
`~/.config/shellac/themes/`.

### Fonts

Shellac uses `font_family` from the config and falls back to common Nerd Fonts and then to
the system monospace font. For prompt themes with icons (Powerlevel10k, starship), install a
[Nerd Font](https://www.nerdfonts.com/) and set it as `font_family`.

## Shell integration

Splits and the sidebar need to know each shell's current directory. VTE learns it from the
OSC 7 escape sequence, which some zsh setups do not emit. If new splits open in the wrong
directory or the sidebar does not follow your `cd`, add the snippet to your `~/.zshrc`:

```sh
shellac --print-shell-integration >> ~/.zshrc
```

Without it, Shellac falls back to reading `/proc/<pid>/cwd`, which also works but cannot see
through nested shells such as `ssh`.

## Troubleshooting

| Problem | Try |
| --- | --- |
| Icons in the sidebar are blank | install `librsvg2-common` (the SVG loader) |
| No menu entry after install | run `shellac --install-desktop`, then log out and back in |
| New splits open in `~` | add the [shell integration](#shell-integration) |
| Prompt shows boxes instead of symbols | use a Nerd Font as `font_family` |
| Starting it again does nothing | Shellac is single-instance: it brings the running window forward |
| A program using the mouse (vim, tmux) also gets your right-click | the menu opens next to the program's own reaction; set `context_menu = false` to turn the menu off |
| Want debug output | `shellac --debug` |

## Development

```sh
git clone <repository-url> shellac && cd shellac
python3 -m venv --system-site-packages .venv    # the system packages provide PyGObject
. .venv/bin/activate
pip install -e '.[dev]'

pytest -q                # unit tests, no display needed
ruff check .             # lint
python3 -m shellac       # run from the checkout
```

The configuration, theme, keybinding, pane-tree and file-tree model code does not import
GTK, so it is covered by plain unit tests. The window and widgets are checked by hand and with
scripted runs under Xvfb. If you installed Shellac with pipx, quit it first: a second start is
handed to the Shellac that is already running, which opens the window instead. Or give the
checkout its own session: `dbus-run-session -- env XDG_STATE_HOME=/tmp/shellac-test python3 -m
shellac`.

Design decisions, milestone history and testing notes are in
[docs/design-notes.md](docs/design-notes.md). The project follows these rules: the pane layout
is a plain data structure kept separate from GTK, nothing blocks the GTK main loop, every
user-visible setting is in the config file, and code is type-hinted and ruff-clean.

Known limits: the "something is still running" prompt and the
finished-command notifications watch the program in the foreground of each pane, so they do
not see background jobs or a shell started inside a pane, and a notification cannot tell
whether a command succeeded.

## License

Shellac is free software under the **GNU General Public License v3.0 or later**; see
[`LICENSE`](LICENSE). Copyright (C) 2026 Christoffer Ljung Ahlstedt.

The file-type icons come from [Material Icon Theme](https://github.com/material-extensions/vscode-material-icon-theme)
(MIT) and the logos remain trademarks of their owners; see
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
