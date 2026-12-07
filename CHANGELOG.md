# Changelog

Facet Dusk versions follow `YYYY.MM.N`. The build number counts official releases.

## 2026.12.1 · Build 3

### Palette

- Rebuilt the palette as eight cool accents: cyan, aqua, sapphire, amethyst, violet, magenta, mint and emerald. Normal tiers share a narrow OKLCH lightness band, and each bright tier steps up evenly.
- Replaced the neutral grays with indigo-tinted surfaces and periwinkle text. Body text measures about 11.5:1 on the canvas, and text on the selection measures about 7.4:1.
- Gave every color one meaning across all integrations. Emerald marks success and additions, magenta errors and deletions, amethyst warnings and edits, cyan search, paths and the cursor, and violet the interface accent.
- Added tests for the cool-hue band, chroma floors and ceilings, perceptual separation, and every token having a consumer.

### Terminal

- Redesigned the Bash prompt: a blank line between commands, exit codes with signal names, command duration, background jobs, the virtual environment, Git conflict counts, and `user@host` only where it matters.
- Added OSC 133 semantic marks for Konsole's shell integration and tmux prompt navigation.
- Added a tmux prefix indicator, a copy/view mode badge, a zoom marker, and themed popups and menus.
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
