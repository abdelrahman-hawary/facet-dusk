# Changelog

Facet Dusk versions follow `YYYY.MM.N`. The build number counts official releases.

## 2026.12.2 · Build 4

### Palette

- Lowered body text to a cool silver at about 12:1 on black, so text no longer glares, and lowered the bold tone to match. The contrast test now holds body text between 10.5:1 and 13:1.
- Tightened every bright tier to +0.055–0.059 lightness over its normal tier. Bright tones now keep 91–99% of the available sRGB chroma instead of fading toward pastel, and every bright tier still measures at least 8:1 on black.

### Terminal

- Redesigned the prompt around a hanging `❱` mark. The context line is indented to the command column, so context and command share one left edge.
- Inside Git, the path now starts at the repository root. The prompt names a rebase, merge, cherry-pick, revert, bisect or `git am` in progress with its step, keeps the branch being rebased, and counts stash entries.
- Added a `ro` marker for directories you can't write to, labeled environments (`py tools`, `conda ml`), and background jobs in shell notation (`&2`).
- The prompt locates the repository without starting a process, so `git` no longer runs on every prompt outside a repository.
- tmux: removed the session dot and the prefix diamond. The session name changes color while the prefix is held, and window numbers are muted beside their names. Activity and bell colors still apply.
- Konsole: the Facet Dusk profile turns off the blue bar Konsole draws beside newly scrolled-in lines. Uninstall restores your previous setting.

### Integrations

- IntelliJ IDEA no longer shows "Cannot update plugin" for the theme. The installer names a local plugin repository as the plugin's update source, never JetBrains Marketplace, and the audit checks it.
- Added an IntelliJ screenshot with the editor and the terminal tool window.

## 2026.12.1 · Build 3

### Palette

- Rebuilt the palette as eight saturated cool accents: cyan, aqua, sapphire, amethyst, violet, magenta, mint and emerald. Each normal tier sits close to the sRGB chroma limit for its hue and lightness, and each bright tier steps up in lightness without fading to pastel.
- Moved the canvas to pure black, with subtly cool surfaces and a crisp near-white text ramp. Body text measures about 14.4:1 on the canvas, and text on the selection measures about 8.4:1.
- Gave every color one meaning across all integrations. Emerald marks success and additions, magenta errors and deletions, amethyst warnings and edits, cyan search, paths and the cursor, and violet the interface accent.
- Added tests for the cool-hue band, chroma floors and ceilings, a pure-black canvas, perceptual separation, and every token having a consumer.

### Terminal

- Redesigned the Bash prompt: a context line separated by space alone, a bold `❯` that turns magenta after a failure, a blank line between commands, exit codes with signal names, command duration, background jobs, the virtual environment, Git conflict counts, and `user@host` only where it matters. The frame and `FACET_DUSK_FRAME` are gone.
- Added OSC 133 semantic marks for Konsole's shell integration and tmux prompt navigation.
- Removed the tmux status-bar dividers and quieted pane borders. Added a prefix indicator, a copy/view mode badge, a zoom marker, and themed popups and menus.
- Added role labels to the `facet-dusk-palette` inspector, aligned fastfetch keys, and gave regex escapes their own syntax color in bat.

### Integrations

- Added a full IntelliJ IDEA theme: a UI theme built on Islands Dark with recolored icons, an editor scheme for syntax, diffs, debugger, terminal and consoles, and an editable scheme copy that keeps your fonts.
- Added `install --live` to update Konsole's colors while Konsole runs.
- The audit now checks every managed Konsole profile key and the IntelliJ plugin, its selection and its scheme.

### Fixes

- Profile keys added to an existing Konsole group now go before the group's trailing blank line.
- Shells that upgrade from an earlier release no longer keep the old `JQ_COLORS` or the old `PS0` hook.
- Removed the stale Zed screenshot, which showed the previous palette.

## 2026.11.2 · Build 2

- Unified the terminal palette.

## 2026.11.1 · Build 1

- First release.
