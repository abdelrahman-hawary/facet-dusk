# Changelog

Facet Dusk versions follow `YYYY.MM.N`. The build number counts official releases.

## 2026.12.7 · Build 9

### Prompt

- The context line now opens with one long violet arrow. The connector's corner turns into a heavy shaft eight cells long, and a sharp head points at the path, so the arrow reads at a glance at normal size, well past the input line's short two-cell lead. In Konsole the head is the solid Powerline triangle (U+E0B0, in JetBrains Mono), a full row high, and meets the path segment's slanted edge. Other terminals get a `▶` head one cell clear of the fill, and the ASCII form is `+-------->`. The path starts in column 13 in every tier.
- The input line is unchanged: a short `└─` lead into the compact cyan `⟫` segment, magenta after a failure.
- Rechecked both renders: Konsole 26.08.3 with tmux 3.8, and the IntelliJ IDEA 2026.3 terminal. A pixel audit of the terminal screenshot finds no gray, near-white or warm color beyond glyph-edge blends.

## 2026.12.6 · Build 8

### IntelliJ

- Uninstall now restores the theme plugin's previous update source after IntelliJ has re-saved it. The IDE rewrites the local repository path in its `$USER_HOME$` form, which uninstall used to miss, leaving the plugin pointed at a repository it then deleted.
- `audit` no longer reports drift after ordinary IntelliJ use. A user scheme the IDE re-saved as a partial save (only fonts, with every color taken from the bundled Facet Dusk scheme) is resolved against that scheme before comparing, and the `$USER_HOME$` form of the update source counts as the installer's own. A partial save that overrides a palette color still counts as drift.
- Reinstalling leaves those equivalent IDE-saved files untouched, so a deploy gives Backup and Sync nothing to upload.

## 2026.12.5 · Build 7

### Prompt

- The context line now rises into its first segment over a cell and a half at a shallow angle, so its opening runs farther than the input line's and no longer parallels it. In Konsole two legacy-computing wedges (U+1FB4A, U+1FB41) form one straight slope, at a third of the steepness of the input segment's edge. Other terminals get a violet `╱` after the connector. The input segment keeps its compact, steep edge.
- Removed the `◈` location mark and its palette role. The path now starts in the same column as typed commands in every tier, and continuation lines keep `⟫` under the input mark.
- Rechecked both renders: Konsole 26.08.3 with tmux 3.8, and the IntelliJ IDEA 2026.3 terminal. A pixel audit of the terminal screenshot finds no gray, near-white or warm color beyond glyph-edge blends.

## 2026.12.4 · Build 6

### Prompt

- Redesigned the Bash prompt around two connected lines. A thin violet connector (`┌─`, `└─`) joins the context line to the input line. Context sits on chamfered indigo segments, one for `user@host` where it shows, one for the path and one for Git. The segments alternate the surface and hover fills and stand one cell of canvas apart. The environment, jobs, duration and exit status follow on the canvas.
- The input line ends in a compact cyan segment carrying a bold black `⟫`, which turns magenta after a failed command. The location mark `◈`, the input mark and the continuation mark `⟫` share one column, and the path and the typed command start together two columns later.
- In Konsole, segment edges are slanted. They use Unicode legacy-computing wedges, which Konsole draws itself at exact cell geometry. Other terminals get the same layout with square edges drawn from background fill alone, because fonts draw block glyphs shorter than many terminals' line height. Locales without UTF-8 get an ASCII form. `FACET_DUSK_GLYPHS=geometric`, `square` or `ascii` overrides the choice. Every glyph comes from JetBrains Mono or is drawn by Konsole, so no Nerd Font is needed.
- Text keeps its contrast on the segments: path text measures at least 4.98:1, Git status at least 5.6:1, and the input mark 8.0:1 on cyan and 6.6:1 on magenta. Eleven new palette roles reuse existing tokens, so the palette gains no colors, and the unused `prompt.fail` role is gone.
- Rendering a prompt costs about 0.2 ms more than before outside Git. Inside a repository it still starts one `git` process.
- Tests pin every tier's layout and column alignment, the failure fill, and the geometric tier running through tmux and Readline. Recaptured both screenshots; a pixel audit finds no gray, near-white or warm color in the terminal render beyond glyph-edge blends.

## 2026.12.3 · Build 5

### Palette

- Replaced the silver text ramp with periwinkle at a single hue, ordered by lightness. Body text measures 10.8:1 on black and uses 73% of the sRGB chroma available at its lightness, up from 43%. The bold tone drops from 15.8:1 to 12.5:1, and no color is lighter than OKLCH L 0.85, so nothing reads as white or near-white.
- Moved surfaces, borders and the gutter from gray-violet to deep indigo. The current-match text changed from a glacial near-white to a vivid sky cyan, at 13.4:1 on black and 7.2:1 on its band.
- Rebalanced the accents to one lightness band. Every normal tier sits between OKLCH L 0.65 and 0.70, at 6.5–8.4:1 on black (6.4–12.0:1 before), so mint, aqua and cyan no longer outshine violet and magenta. Bright tiers measure 8.3–10.4:1 (8.0–14.4:1 before), and the lightest accent drops from L 0.855 to 0.760.
- Each normal tier keeps at least 88% of its hue's sRGB chroma, except magenta and amethyst, which stop at the 0.215 neon cap. Emerald stays at hue 147, clear of lime. The closest pair of normal tiers is ΔE 9.0 apart (8.9 before).

### Tests and integrations

- The tests measure chroma as a share of the sRGB gamut, so the gray floor means the same for a dark surface and for light text. They fail on any gray, silver, near-white or warm color in the palette or the generated IntelliJ theme, hold the normal tiers within 0.05 lightness of each other, and keep ANSI 7, 8 and 15 periwinkle.
- IntelliJ: the light end of each accent ramp is now lightened at the family's own hue. Mixing in the periwinkle text tone would have turned greens and teals gray.
- IntelliJ: recolored 87 keys that Islands Dark sets to literal stock colors, which had stayed gray or amber, including the window frame, the trial button in the toolbar, shadows and badges. Also mapped the 97 step names Islands inherits from ExperimentalDark (`Gray1` to `Gray14`, `Red7` and so on) onto Facet Dusk ramps, and colored the five icon badge dots, which no bundled theme sets.
- Uninstall now removes `~/.inputrc`, `~/.gitconfig` and the tmux config file when install created them and nothing but its own seed is left. A file you added lines to stays.
- Recaptured both screenshots with grayscale antialiasing and audited every pixel. Apart from glyph edges that blend a palette color into its background, no pixel in the terminal render is gray, near-white or warm. The IntelliJ render has none either, except 137 pixels of white letters that no theme can recolor: the IntelliJ logo, the project avatar's initial and the `TS` file badge.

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
