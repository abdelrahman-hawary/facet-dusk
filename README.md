# Facet Dusk

A cool dark color system for terminals and editors. Eight deep, saturated accents (cyan, aqua, sapphire, amethyst, violet, magenta, mint and emerald) sit on a pure-black canvas at one balanced lightness, so no family outshines another, and each is tuned close to the sRGB chroma limit for its hue. Each color has one job: emerald marks additions and success, magenta marks deletions and errors, amethyst marks warnings and edits, cyan marks search and paths, and violet is the interface accent. Text is periwinkle rather than silver: body text measures about 11:1 on black, and every text tone, surface and border keeps a clear cool hue. The palette has no gray, silver, white or near-white, and no orange, amber or yellow. Tests enforce the hue band, chroma floors measured against the sRGB gamut, a lightness ceiling and the contrast targets, and the screenshots below were checked pixel by pixel.

![The two-line prompt with bat, a Git diff, ripgrep, fastfetch, jq and a failed command, in tmux on Konsole](docs/images/terminal.png)

![The IntelliJ IDEA theme with a TypeScript file in the editor and the prompt in the terminal tool window](docs/images/intellij.png)

## Try it

From a full Git checkout, generate the themes and open the ANSI inspector. These commands write only to the checkout.

```bash
python3 -B -m facet_dusk build
./build/bin/facet-dusk-palette
```

The inspector lists each ANSI slot with its role and pairs the indexed swatch with its truecolor value. A difference shows how your current terminal interprets that slot. For a standalone editor theme, copy `build/zed/facet-dusk.json` to Zed’s themes directory and select **Facet Dusk**. The IntelliJ theme plugin is at `build/jetbrains/facet-dusk-theme.jar`.

## The prompt

The Bash prompt draws two connected lines. A violet connector runs from the context line down to the input line. On the context line it turns into one long arrow, a heavy eight-cell shaft with a sharp head that points at the path. Context sits on chamfered indigo segments. The input line keeps a short lead and ends in a small cyan segment with a bold `⟫`, which turns magenta after a failed command. Continuation lines put a quiet `⟫` under the input mark. A blank line separates each command's output from the next prompt, and each segment appears only when it has something to say.

```text
┍━━━━━━━━▶  spectra/web   feature rebase 2/5 !1 +2 ~1 ?3 ≡1   2.4s  ✗ 1
└─ ⟫ git rebase --continue
```

In Konsole, segment edges are slanted, so each segment is a parallelogram. The slants are Unicode legacy-computing wedges, which Konsole draws itself at exact cell geometry. There the arrowhead is the solid Powerline triangle, a full row high, and it meets the path segment's slanted edge. Other terminals get the same layout with square edges, drawn from background fill alone because fonts draw block glyphs shorter than many terminals' line height, and the arrow ends in a plain `▶` one cell before the path. Locales without UTF-8 get an ASCII form. Every glyph comes from JetBrains Mono or is drawn by Konsole, so no Nerd Font is needed.

- **Path:** the first segment. Inside a Git repository the path starts at the repository root, in bold (`spectra/web`). Elsewhere it starts at `~` or `/`, with the current directory in bold. A directory you can't write to gets `ro`.
- **Git:** a segment of its own: the branch, or `@` and a short commit when detached. During a rebase, merge, cherry-pick, revert, bisect or `git am` it names the operation and the rebase step, and keeps showing the branch being rebased. Then conflicts (`!`), staged additions (`+`), modifications (`~`), deletions (`-`), untracked files (`?`), commits ahead (`↑`) and behind (`↓`), and stash entries (`≡`). Outside a repository the prompt starts no `git` process.
- **Environment:** on the canvas after the segments, the Python virtual environment (`py tools`) or Conda environment (`conda ml`), and background jobs in shell notation (`&2`).
- **Feedback:** the duration of slow commands (`2.4s`, `3m 07s`) and the exit status with its signal name (`✗ 130 INT`). A failed command turns the input segment magenta; pressing Enter on an empty line clears the failure.
- **Identity:** `user@host` gets a segment before the path, only for root, over SSH or inside a container, where it matters.
- **Shell integration:** OSC 133 marks tell Konsole where each prompt, command and output starts, for its semantic selection and prompt jumps. They also give tmux the positions its `next-prompt` and `previous-prompt` copy-mode commands use.

The tmux status bar sits on the canvas with no dividers or marker glyphs. The session name changes color while the prefix key is held, a badge appears in copy or view mode, window numbers stay muted beside their names, and pane borders stay quiet. Glyphs fall back to ASCII outside UTF-8 locales.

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
| Konsole | Installs a named profile and colorscheme, and turns off the blue bar Konsole draws beside newly scrolled-in lines. Pass `--set-default-konsole` to select the profile. |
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
| `FACET_DUSK_PATH_DEPTH=N` | Keep N trailing path segments, below the repository root inside Git (default 3). |
| `FACET_DUSK_GLYPHS=geometric`, `square` or `ascii` | Choose the segment edges. By default Konsole gets `geometric`, other UTF-8 terminals `square`, and other locales `ascii`. |

IntelliJ IDEA 2026.3 warns at startup about any plugin whose update source it can't identify. The installer names a local plugin repository, `~/.config/facet-dusk/jetbrains/updatePlugins.xml`, as the theme plugin's source, so the warning doesn't appear and updates still come from the installer. Facet Dusk never uses JetBrains Marketplace as the source, because anyone could publish a plugin there under the same id. The source setting stays on this machine, but if Settings Sync is on, IntelliJ may sync the theme selection to your other installations. A few letters stay white because no theme can reach them: the IntelliJ logo, the initial on a project avatar, which IntelliJ draws in code, and letters on some stock icons, such as the `TS` on a TypeScript file badge, which use the SVG keyword `white` while IntelliJ recolors only hex values.

```bash
python3 -B -m facet_dusk uninstall
```

Removal clears managed includes and runtime files, and deletes a dotfile that install created, such as a new `~/.inputrc`, unless you added lines to it. It restores the previous Konsole default if Facet Dusk is still selected, and retains a profile you subsequently customized. With IntelliJ closed, it removes the theme plugin and its local repository and restores the previous UI theme, editor scheme and update source. An `--idea-scheme` edit and the Zed export remain yours.

## Verify and develop

The exercised environment is Fedora 44 KDE, x86-64, Python 3.14 and Bash 5.3. The Python tooling uses the standard library. The full suite also exercises installed applications and requires Git, bat, jq, ripgrep, tree, tmux, fastfetch and util-linux `script`. Rendering was checked in Konsole 26.08.3 with tmux 3.8, jq 1.8.1, bat 0.26.1 and fastfetch 2.68.1, and in IntelliJ IDEA 2026.3 (interface, editor and terminal tool window). The Zed theme is generated and validated but was not rendered for this release.

```bash
python3 -B -m facet_dusk verify
python3 -B -m facet_dusk docs
python3 -B -m facet_dusk version
```

Edit [the palette](palette/facet-dusk.json) to change a color or its semantic role. The [generated reference](docs/PALETTE.md) lists the ANSI mappings, OKLCH values, surface blends and measured contrast. The [changelog](CHANGELOG.md) records each release.

After deployment and visual acceptance, maintainers run `python3 -B -m facet_dusk release` in a clean, fully tagged checkout. It verifies the installation and records an annotated local tag. Versions follow `YYYY.MM.N`, starting at 1 each month. Build counts official releases across months. Building, testing and reinstalling leave both numbers alone.

[MIT license](LICENSE)
