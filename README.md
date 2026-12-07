# Facet Dusk

A cool dark color system for terminals and editors. Eight saturated accents (cyan, aqua, sapphire, amethyst, violet, magenta, mint and emerald) sit on a pure-black canvas, each tuned close to the sRGB chroma limit for its hue and lightness. Each color has one job: emerald marks additions and success, magenta marks deletions and errors, amethyst marks warnings and edits, cyan marks search and paths, and violet is the interface accent. Body text is a crisp, cool near-white. The palette has no orange, amber, yellow, flat gray, pastel or pure white; tests enforce the hue band, chroma floors and ceilings, and contrast targets.

![The two-line prompt with bat, a Git diff, ripgrep, fastfetch, jq and a failed command, in tmux on Konsole](docs/images/terminal.png)

## Try it

From a full Git checkout, generate the themes and open the ANSI inspector. These commands write only to the checkout.

```bash
python3 -B -m facet_dusk build
./build/bin/facet-dusk-palette
```

The inspector lists each ANSI slot with its role and pairs the indexed swatch with its truecolor value. A difference shows how your current terminal interprets that slot. For a standalone editor theme, copy `build/zed/facet-dusk.json` to Zed’s themes directory and select **Facet Dusk**. The IntelliJ theme plugin is at `build/jetbrains/facet-dusk-theme.jar`.

## The prompt

The Bash prompt uses two lines: context on the first and a bold `❯` on the second, with a blank line between a command's output and the next prompt. Segments are separated by space alone, with no frame, rules or separator glyphs.

- **Directory and Git:** a shortened path with the leaf in bold, then the branch with conflict, staged, modified, untracked, ahead and behind counts.
- **Feedback:** the duration of slow commands (`2.4s`, `3m 07s`), the exit status with its signal name (`✗ 130 INT`), background jobs (`◆ 2`) and the active Python virtual environment. A failed command tints the `❯` magenta; pressing Enter on an empty line clears the failure.
- **Identity:** `user@host` appears only for root, over SSH or inside a container, where it matters.
- **Shell integration:** OSC 133 marks tell Konsole where each prompt, command and output starts, for its semantic selection and prompt jumps. They also give tmux the positions its `next-prompt` and `previous-prompt` copy-mode commands use.

The tmux status bar sits on the canvas without dividers. It shows a `◆` while the prefix key is held and a badge in copy or view mode, and pane borders stay quiet. Glyphs fall back to ASCII outside UTF-8 locales.

## Install on Linux

Preview the destinations, then install into your own account. Start a new interactive Bash session to load the prompt and tool colors.

```bash
python3 -B -m facet_dusk install --dry-run
python3 -B -m facet_dusk install
python3 -B -m facet_dusk audit
```

The installer refuses to touch Konsole's files while Konsole runs. To update its colorscheme and profile colors in place, pass `--live`. Open windows keep the colors they loaded; new Konsole instances use the update. `--live` doesn't combine with `--set-default-konsole`, because Konsole rewrites `konsolerc` while it runs.

| Integration | What changes |
| --- | --- |
| Konsole | Installs a named profile and colorscheme. Pass `--set-default-konsole` to select it. |
| Bash and Readline | Adds marked includes for the prompt, file types, completion, grep, jq, and less/man text attributes. |
| Git and tmux | Includes generated settings for diffs, status, pane borders, and the status bar. |
| bat and ripgrep | Installs syntax highlighting and search colors, with indexed output when truecolor is unavailable. An explicit `BAT_THEME` takes precedence. |
| fastfetch | Installs a standalone preset. Pass `--fastfetch-default` to use it as the default when that path is free. |
| IntelliJ IDEA | With IDEA closed, `--with-jetbrains` installs a theme plugin and selects its UI theme and an editable copy of its editor scheme. The theme builds on Islands Dark and covers the interface, icons, syntax, the terminal and run consoles. The scheme keeps the font and line spacing of the scheme it replaces. `--idea-scheme PATH` instead updates only terminal and console colors in that scheme. |
| Zed | `--zed-theme PATH` writes a standalone theme file. Theme selection stays in Zed. |

Set `FACET_DUSK_DISABLE=1` before sourcing Bash to opt out. These variables adjust the prompt:

| Variable | Effect |
| --- | --- |
| `FACET_DUSK_GIT=0` | Omit the Git segment. |
| `FACET_DUSK_SPACING=0` | Remove the blank line before each prompt. |
| `FACET_DUSK_IDENTITY=1` or `0` | Always or never show `user@host`. |
| `FACET_DUSK_MARKS=0` | Omit the OSC 133 marks. |
| `FACET_DUSK_DURATION_MIN=N` | Show durations from N seconds (default 2). |
| `FACET_DUSK_PATH_DEPTH=N` | Keep N trailing path segments (default 3). |

IntelliJ IDEA 2026.3 may show a "Cannot update plugin" notice for the theme, as it does for every plugin installed from disk. Dismiss it, and don't select JetBrains Marketplace as its source: the installer updates the plugin. If Settings Sync is on, IntelliJ may sync the theme selection to your other installations.

```bash
python3 -B -m facet_dusk uninstall
```

Removal clears managed includes and runtime files. It restores the previous Konsole default if Facet Dusk is still selected, and retains a profile you subsequently customized. With IntelliJ closed, it removes the theme plugin and restores the previous UI theme and editor scheme. An `--idea-scheme` edit and the Zed export remain yours.

## Verify and develop

The exercised environment is Fedora 44 KDE, x86-64, Python 3.14 and Bash 5.3. The Python tooling uses the standard library. The full suite also exercises installed applications and requires Git, bat, jq, ripgrep, tree, tmux, fastfetch and util-linux `script`. Rendering was checked in Konsole 26.08.3 with tmux 3.8, jq 1.8.1, bat 0.26.1 and fastfetch 2.68.1, and in IntelliJ IDEA 2026.3. The Zed theme is generated and validated but was not rendered for this release.

```bash
python3 -B -m facet_dusk verify
python3 -B -m facet_dusk docs
python3 -B -m facet_dusk version
```

Edit [the palette](palette/facet-dusk.json) to change a color or its semantic role. The [generated reference](docs/PALETTE.md) lists the ANSI mappings, OKLCH values, surface blends and measured contrast. The [changelog](CHANGELOG.md) records each release.

After deployment and visual acceptance, maintainers run `python3 -B -m facet_dusk release` in a clean, fully tagged checkout. It verifies the installation and records an annotated local tag. Versions follow `YYYY.MM.N`, starting at 1 each month. Build counts official releases across months. Building, testing and reinstalling leave both numbers alone.

[MIT license](LICENSE)
