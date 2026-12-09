# Configuration reference

Shellac reads `$XDG_CONFIG_HOME/shellac/config.toml` (default `~/.config/shellac/config.toml`).
Every setting has a default, and a missing or partial file is fine. An invalid value logs a
warning, shows one toast, and falls back to its default; it never crashes. Shellac never
rewrites your config file.

User themes go in `~/.config/shellac/themes/*.toml` (see [Themes](#themes)).
`shellac --help` lists the command-line flags.

## All settings with their defaults

```toml
[general]
shell = ""               # empty = $SHELL, then /bin/zsh, then /bin/bash
login_shell = true       # start the shell with -l
scrollback_lines = 10000
restore_session = true   # reopen the tabs, splits and directories of the last session
confirm_close_running = true  # ask before closing a pane, tab or window with a command running
allow_trusted_workspaces = true  # offer "Always Run" when a workspace would run commands
finished_tab_marker = true    # mark a background tab when a long command ends in it
finished_notification = true  # desktop notification for that while Shellac is not the active window
finished_after_seconds = 10   # only commands that ran at least this long are reported
clickable_urls = true    # clicking a URL in the output opens it
link_activation = "click"  # click | ctrl_click: what opens a link
context_menu = true      # right-click menu (copy, paste, select all, splits, link actions)
search_case_sensitive = false
search_wrap_around = true

[window]
width = 1000
height = 640

[panes]
resize_step = 40         # pixels moved by one keyboard resize

[tabs]
autohide = true          # hide the tab bar while only one tab is open

[appearance]
theme = "catppuccin-mocha"
follow_system_scheme = false             # true: pick dark_theme or light_theme by the system
dark_theme = "catppuccin-mocha"
light_theme = "one-light"
font_family = "JetBrainsMono Nerd Font"   # falls back to FiraCode/Iosevka NF, then Monospace
font_size = 12
opacity = 0.95           # terminal background only, never the text
padding = 8
cursor_shape = "block"   # block | ibeam | underline
cursor_blink = true
zoom_scope = "pane"      # pane | window: what Ctrl+plus / Ctrl+minus resize
zoom_step = 0.1

[sidebar]
visible = true           # first-launch default; afterwards the remembered state wins
width = 260              # same
follow_cwd = true        # the root follows the focused pane's directory
show_hidden = false      # H toggles it while the tree is focused
hide_gitignored = false  # true hides ignored entries; false dims them (I toggles)
git_status = true        # color and mark changed files (needs git)
on_file_activate = "editor_split"   # editor_split | editor_tab | command_split | command_tab
                                    # | run | paste_path | desktop_open
file_command = ""        # for command_*: argv template, e.g. "bat --paging=always {path}"
keep_pane_open = true    # command_* and run: wait for Enter after the command exits
always_show = [".gitignore"]        # dotfiles shown even while show_hidden = false
file_type_icons = true   # language/file-type logos in the tree (false = plain icons)
on_dir_activate = "cd"              # cd | reroot
editor = ""              # empty = $VISUAL, then $EDITOR, then nano/vim/vi (may include arguments)
editor_split_direction = "right"    # right | down
reveal_in_root = true    # a cd inside the shown tree expands to it instead of re-rooting
indent = 16              # pixels per tree level

[sidebar.open_with]      # per-extension override of the activation command
# py = "vim {path}"
# sh = "bash {path}"

[keybindings]
copy = "<Ctrl><Shift>c"
paste = "<Ctrl><Shift>v"
```


## Keybindings

Keybindings use GTK accelerator syntax (`<Ctrl><Shift>c`). If two actions share an
accelerator, a warning is logged and shown as a toast.

A value is one accelerator, or a list of them to give an action several shortcuts (the first
is the primary one). An empty list leaves the action without a shortcut:

```toml
[keybindings]
split_right = ["<Ctrl><Shift>e", "<Ctrl><Alt>r"]
paste = []                         # no shortcut
```

You do not have to edit this by hand: the command palette (`Ctrl+Shift+Space`, then the pen
button; changes apply when you press Save) edits exactly these lines. It only changes the lines of the actions you edit, so your
comments and the rest of the file stay as they are. If the file uses a layout it will not guess
at (for example `keybindings = { ... }` as an inline table) it asks you to edit by hand.

| Action name | Default | Does |
| --- | --- | --- |
| `split_down` | `<Ctrl><Shift>o` | new pane below |
| `split_right` | `<Ctrl><Shift>e` | new pane to the right |
| `close_pane` | `<Ctrl><Shift>w` | close the pane |
| `zoom_pane` | `<Ctrl><Shift>z` | zoom or unzoom the pane |
| `focus_left/right/up/down` | `<Ctrl><Alt>Arrow` | move focus |
| `resize_left/right/up/down` | `<Ctrl><Shift><Alt>Arrow` | move the divider (the sidebar's when it has focus) |
| `new_tab`, `next_tab`, `prev_tab` | `<Ctrl><Shift>t`, `<Ctrl>Page_Down`, `<Ctrl>Page_Up` | tabs |
| `new_window` | `<Ctrl><Shift>i` | a new window in the focused pane's folder |
| `goto_tab_1` ... `goto_tab_9` | `<Alt>1` ... `<Alt>9` | jump to a tab |
| `copy`, `paste` | `<Ctrl><Shift>c`, `<Ctrl><Shift>v` | clipboard |
| `search` | `<Ctrl><Shift>f` | search the scrollback |
| `zoom_in`, `zoom_out`, `zoom_reset` | `<Ctrl>plus`, `<Ctrl>minus`, `<Ctrl>0` | font size |
| `cycle_theme`, `reload_config` | `<Ctrl><Shift>p`, `<Ctrl><Shift>r` | themes and config |
| `command_palette` | `<Ctrl><Shift>space` | open the command palette |
| `settings` | `<Ctrl>comma` | open the settings window |
| `workspaces` | `<Ctrl><Alt>w` | open the recent-workspaces menu |
| `toggle_sidebar`, `focus_sidebar` | `<Ctrl><Shift>b`, `<Ctrl><Alt>b` | sidebar |

## Sidebar file activation

`on_file_activate` decides what clicking (double-clicking) a file does:

| Mode | Effect |
| --- | --- |
| `editor_split` (default) | open the editor in a new split (`editor`, else `$VISUAL`, `$EDITOR`, then nano/vim/vi) |
| `editor_tab` | the same, in a new tab |
| `command_split`, `command_tab` | run `file_command` in a split or tab |
| `run` | execute the file itself (must be executable; otherwise a toast explains) |
| `paste_path` | paste the shell-quoted path at the prompt |
| `desktop_open` | hand the file to the desktop's default application |

`file_command` is an argument template with the placeholders `{path}`, `{dir}` and `{name}`.
It is run as an argument list, never through a shell, so file names with spaces or quotes
are safe. `[sidebar.open_with]` maps a file extension to its own command and wins over the
mode, for example `py = "vim {path}"`. With `keep_pane_open = true` a pane running a command
stays open until you press Enter, so the output can be read.

## Themes

Bundled: `catppuccin-mocha` (default), `tokyo-night`, `gruvbox-dark`, `nord` and `one-light`.
**Ctrl+Shift+P** cycles through them, recoloring every pane, tab and the window chrome at
once. Set one permanently with `theme = "nord"`.

To add your own, drop a `.toml` file into `~/.config/shellac/themes/` (created on first
start). Copy one of the bundled files from the installed package as a template: `terminal`
colors, a 16-entry `palette`, and `ui` colors for the chrome. A user theme with the same
file name as a bundled one replaces it. With `follow_system_scheme = true`, `dark_theme` or
`light_theme` is chosen by the desktop's dark/light preference and changes when it does.

## The settings window

`Ctrl+,` (or the gear in the title bar) opens a window with Appearance, Terminal and Sidebar
pages, plus a Keybindings page that opens the shortcut editor. Changes are a draft: Save writes
them, Cancel drops them, Reset puts every default into the draft, and closing with unsaved
changes asks first. The exception is the Appearance page: its options (theme, font,
opacity, cursor, spacing and so on) are previewed live while you change them, but only written
on Save; Cancel puts the saved look back. The theme row also follows the theme in effect, so
switching with `Ctrl+Shift+P` while the window is open updates it.

Saving edits only the lines that changed, so comments and your own layout survive. A value
equal to the default removes its line, and a table left empty disappears. Options that are
not in the window (window size, `always_show`, `[sidebar.open_with]`)
stay in the file. If the file uses a layout the window will not guess at, such as
`appearance = { ... }` on one line, it asks you to edit the file by hand instead.

## Session restore

With `restore_session = true` (the default) Shellac reopens the windows, tabs, split layout,
divider positions, zoomed pane, focused pane and selected tab of your last session. This
happens on the first start from your home folder (the menu, a shortcut); a start from another
folder, or with options such as `-e`, opens just that window. Each pane starts a
fresh shell in the directory it was in; running programs are **not** restarted, and scrollback
is not kept. Panes that run a single command (an editor opened from the sidebar) are left out.
A directory that no longer exists falls back to your home directory.

The session is kept in `~/.local/state/shellac/state.json`, never in your config, and is
saved when a window closes and whenever the sidebar is toggled or resized. Closing one of
several windows leaves it out of the session; closing the last one keeps it. When the last
shell exits (you closed every tab), the session is cleared and the next start is a single fresh tab. Set `restore_session = false`
to always start fresh; the saved session is then discarded.

## Closing while something runs

With `confirm_close_running = true` (the default) Shellac asks before it closes a pane, a tab
(its × button) or the window while a command is running in the foreground of a pane, for
example `make`, `ssh` or an editor opened from the sidebar. The question names what is running.
It does not ask when the shell is just sitting at a prompt, or when a program exits by itself
and its pane closes. A shell started inside a pane (a plain `bash`) looks like the pane's own
shell and is not counted. Programs running in the background of a shell (`sleep 100 &`) are not
counted either.

## Finished commands

When a command that ran for at least `finished_after_seconds` (default 10) ends, Shellac tells
you in the way that fits where you are:

- **Another tab is showing:** the tab gets a marker (`finished_tab_marker`), which clears when
  you select it.
- **Shellac is not the active window:** a desktop notification (`finished_notification`) names
  the command and how long it ran. Clicking it brings the window forward, and it is withdrawn
  when you come back. If the finished command's tab is not the one showing, it is marked too.
- **You are looking at it:** nothing, since the output is right there.

It works with any shell and needs no setup: Shellac notices when the program in the foreground
of a pane's terminal hands it back to the shell. So it reports *that* a command ended and how
long it ran, but not whether it succeeded, and a shell started inside a pane (a plain `bash`,
or `ssh` into a machine, whose session counts as one command) is treated like any other
program. The name shown is the last program seen in the foreground, so a `make` may be reported
as the compiler it ran last. Commands run in the background of a shell (`sleep 100 &`) are not
tracked. Set both options to `false` to turn it off.

## Workspaces

A workspace is a saved layout for a project: tabs, splits, a directory for each pane and,
if you want, a command to start in it. It lives in a file called `.shellac.toml` in the project
folder (so you can keep it in version control) and is opened from the sidebar: right-click the
folder (or the file) and choose **Open Workspace**. The entry only appears where the file exists.

**Starting one.** Arrange a tab the way you like (split, resize), then right-click the project
folder and choose **Start a Workspace in This Folder…**. A small dialog lists each pane (left,
top right and so on) with a **Folder** (the button picks one; empty means the project folder
itself) and a **Command** to type when the pane opens. **Create** writes `.shellac.toml`. The
file starts with comments that explain every option with examples, so you can also edit it by
hand: **Save and Edit as Text** in the dialog saves and opens it in your editor (see the
sidebar settings).

**Updating one.** Where the file exists the menu offers **Update Workspace with Current
Layout…** instead. The layout comes from the current tab; each pane keeps its folder and
command from the file as long as the number of panes is the same (otherwise the dialog says
the panes were re-read from the tab). Saving from the dialog rewrites the whole file, so
comments you added by hand are not kept; use **Cancel** and edit the file as text to keep them.

```toml
[[tab]]
split = "right"                 # "right" is side by side, "down" is stacked
ratio = 0.35                    # share of the first of two panes (default 0.5)
[[tab.pane]]
dir = "api"                     # relative to this folder; "~" and absolute paths work
run = "nvim ."                  # typed into the new shell
[[tab.pane]]
split = "down"                  # a pane that has panes of its own is split again
[[tab.pane.pane]]
run = "npm run dev"
[[tab.pane.pane]]
dir = "logs"
focus = true                    # this pane gets the keyboard (default: the first)

[[tab]]                         # a second tab; with no panes it is one terminal
dir = "web"
run = "git status"
```

- A table with no `pane` entries is one terminal (`dir`, `run`, `focus`). A table with `pane`
  entries is a split (`split`, `ratio`) or a tab. `dir` on a split or tab is the default for
  everything inside it.
- More than two panes in one split share the space equally; `ratio` only applies to two.
- A `dir` that does not exist is reported and the default is used. Mistakes in a value are
  reported in a short message and the default is used; a file that is not valid TOML opens
  nothing and says which line is wrong.
- Opening adds new tabs; it does not touch the ones you have.

**Commands.** A workspace file can come from a repository you cloned, so when a workspace would
run commands Shellac lists them first and asks. Nothing runs until you press **Run**. The
commands are typed into the shell as if you had typed them (they appear in your shell history),
once the shell has printed its prompt.

**Always Run.** The question has a third button, **Always Run**, for a workspace you use often.
Shellac remembers the folder together with a fingerprint of the commands, in the state file
(not the config). That workspace then opens without asking, until a command in the file is
added, removed or changed (a `git pull` that rewrote it, say): then you are asked again, and
the question says the commands have changed. Turn off `allow_trusted_workspaces` (Settings,
Behavior: "Let me always trust a workspace") to remove the button and to ask every time, even
for workspaces you trusted before; they are trusted again if you turn it back on. Opening
a workspace with no commands never asks.

**From the command line.** `shellac --workspace ~/projects/windlog` opens that project's
workspace in a new window, instead of restoring the last session (the argument is the folder
or its `.shellac.toml`; relative paths work). If Shellac is already running, the running
Shellac opens that window; add `--new-tab` to get the workspace's tabs in the open window
instead. The same question about commands is
asked, unless you chose Always Run. Something that cannot work (no such folder, no file in it)
is reported on the terminal and nothing opens. Use it as a launcher per project, for example a
`windlog.desktop` file with `Exec=shellac --workspace /home/you/projects/windlog`.

**Recent workspaces.** The workspaces button in the title bar (or `Ctrl+Alt+W`) lists the last
ten workspaces you opened or saved, newest first, kept in the state file. Pick one to open it,
with the same question about commands. A folder whose `.shellac.toml` has since been removed
is left out.

## Live reload

The config file and the themes folder are watched. Saving either applies the change to
all open windows and panes within a moment, including fonts, colors, opacity, padding,
the tab bar and keybindings. Ctrl+Shift+R reloads on demand.

- A mistake never breaks a running window: an invalid value, an unknown theme or broken
  TOML logs a warning, shows one toast, and uses the default for that value.
- A theme picked with Ctrl+Shift+P is remembered between sessions (in
  `~/.local/state/shellac/state.json`, never in your config). It survives saving unrelated
  settings, including shortcuts edited in the command palette. It is dropped by Ctrl+Shift+R,
  or when you change `theme`, `dark_theme`, `light_theme` or `follow_system_scheme` in the
  config. While
  following the system scheme, cycling pauses the following until the next reload.
- Settings that only matter at creation (`shell`, `login_shell`, window size) apply to
  new panes and tabs, not to shells that are already running.

