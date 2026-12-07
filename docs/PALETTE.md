# Facet Dusk — Palette Reference

Generated from `palette/facet-dusk.json`. Contrasts are WCAG 2.1 ratios against `#000000`. OKLCH columns list perceived lightness, chroma, and hue in degrees.

## Chromatic Families

| Family | Normal | OKLCH | Contrast | Bright | OKLCH | Contrast | Faint | Contrast |
|---|---|---|---|---|---|---|---|---|
| Magenta | `#F648A5` | 0.676 0.225 352 | 6.39:1 | `#FD6EB0` | 0.730 0.186 354 | 8.03:1 | `#C53A84` | 4.31:1 |
| Amethyst | `#DA5DED` | 0.690 0.230 322 | 6.77:1 | `#E877F9` | 0.745 0.210 322 | 8.44:1 | `#AE4ABE` | 4.52:1 |
| Violet | `#9877FC` | 0.663 0.190 292 | 6.38:1 | `#A891FD` | 0.722 0.154 292 | 8.13:1 | `#7A5FCA` | 4.32:1 |
| Sapphire | `#4F94F9` | 0.670 0.166 258 | 6.94:1 | `#69A9FD` | 0.728 0.140 256 | 8.69:1 | `#3F76C7` | 4.63:1 |
| Cyan | `#23BBF8` | 0.745 0.145 232 | 9.54:1 | `#5CCDFD` | 0.802 0.122 229 | 11.61:1 | `#1C96C6` | 6.23:1 |
| Aqua | `#15CFCF` | 0.775 0.130 195 | 10.86:1 | `#1BE4DF` | 0.832 0.140 192 | 13.21:1 | `#11A6A6` | 7.03:1 |
| Mint | `#22DEA1` | 0.800 0.165 164 | 12.03:1 | `#43F1AD` | 0.855 0.170 162 | 14.42:1 | `#1BB281` | 7.73:1 |
| Emerald | `#29CA59` | 0.736 0.201 148 | 9.69:1 | `#3ADF61` | 0.795 0.215 147 | 11.91:1 | `#21A247` | 6.32:1 |

## Foundation Tokens

| Token | HEX | OKLCH | Contrast | Purpose |
|---|---|---|---|---|
| `canvas` | `#000000` | 0.000 0.000 0 | 1.00:1 | Pure-black terminal and editor background |
| `surface_dim` | `#0D0D19` | 0.166 0.025 283 | 1.09:1 | Chrome and secondary panels |
| `surface` | `#161525` | 0.205 0.032 286 | 1.17:1 | Elevated overlays, active line, the active tmux window |
| `surface_hover` | `#1F1E32` | 0.246 0.038 286 | 1.29:1 | Hover state on rows, buttons, and list items |
| `selection` | `#342361` | 0.314 0.105 292 | 1.56:1 | Violet text and item selection background |
| `search` | `#0F2A52` | 0.289 0.080 258 | 1.47:1 | Sapphire secondary search-match background |
| `search_current` | `#0D515C` | 0.401 0.065 212 | 2.35:1 | Deep cyan band for the active match in grep, ripgrep, less, and editors |
| `text_match` | `#B4F3FD` | 0.925 0.064 208 | 17.18:1 | Glacial cyan text on the active search band |
| `border_subtle` | `#1C1C2C` | 0.234 0.031 284 | 1.25:1 | Indent guides, wrap guides, quiet hairlines |
| `border` | `#2C2B42` | 0.301 0.041 286 | 1.53:1 | Quiet pane and panel dividers; ANSI 0 so black backgrounds read as a raised panel |
| `frame` | `#6D54B7` | 0.521 0.150 292 | 3.60:1 | Structural violet for focus, the active pane border, and UI component outlines |
| `gutter` | `#8282A7` | 0.620 0.056 285 | 5.70:1 | Line numbers in editors and bat |
| `text_disabled` | `#565672` | 0.464 0.045 285 | 2.97:1 | Disabled controls and invisible-whitespace markers |
| `text_muted` | `#8284A6` | 0.624 0.051 282 | 5.80:1 | Comments, separators, hints (ANSI 8) |
| `text_secondary` | `#A0A4C3` | 0.726 0.045 279 | 8.59:1 | Operators, punctuation, Git headers, inactive tmux windows |
| `text_primary` | `#BCC1DD` | 0.816 0.040 277 | 11.81:1 | Cool silver body text for terminals, consoles, and editors (ANSI 7); kept below glare on black |
| `text_intense` | `#D9DFF4` | 0.905 0.029 273 | 15.81:1 | Bold and selected text, active titles (ANSI 15); the lightest tone, used sparingly |

## ANSI 16 Slots

| ANSI | Slot | Reference | HEX | Identity |
|---|---|---|---|---|
| 0 | Black | `@border` | `#2C2B42` | border |
| 1 | Red | `magenta.normal` | `#F648A5` | Magenta |
| 2 | Green | `emerald.normal` | `#29CA59` | Emerald |
| 3 | Yellow | `amethyst.normal` | `#DA5DED` | Amethyst |
| 4 | Blue | `sapphire.normal` | `#4F94F9` | Sapphire |
| 5 | Magenta | `violet.normal` | `#9877FC` | Violet |
| 6 | Cyan | `cyan.normal` | `#23BBF8` | Cyan |
| 7 | White | `@text_primary` | `#BCC1DD` | text primary |
| 8 | Bright Black | `@text_muted` | `#8284A6` | text muted |
| 9 | Bright Red | `magenta.bright` | `#FD6EB0` | Magenta Bright |
| 10 | Bright Green | `emerald.bright` | `#3ADF61` | Emerald Bright |
| 11 | Bright Yellow | `amethyst.bright` | `#E877F9` | Amethyst Bright |
| 12 | Bright Blue | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| 13 | Bright Magenta | `violet.bright` | `#A891FD` | Violet Bright |
| 14 | Bright Cyan | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| 15 | Bright White | `@text_intense` | `#D9DFF4` | text intense |

## Derived Surface Tints

| Token | HEX | Recipe | Purpose |
|---|---|---|---|
| `diff_add_bg` | `#082812` | 20% `emerald.normal` into `canvas` | Added-line diff background band |
| `diff_del_bg` | `#310E21` | 20% `magenta.normal` into `canvas` | Removed-line diff background band and setuid alerts |
| `warning_bg` | `#2C132F` | 20% `amethyst.normal` into `canvas` | Modified/warning surface tint |
| `info_bg` | `#101E32` | 20% `sapphire.normal` into `canvas` | Informational, debugger active line, and incoming merge band |
| `renamed_bg` | `#072532` | 20% `cyan.normal` into `canvas` | Renamed-file surface tint |
| `hint_bg` | `#0F0C19` | 10% `violet.normal` into `canvas` | Inlay-hint and hint-diagnostic surface tint |

## Semantic Roles

### Bash Prompt

| Role | Reference | HEX | Label |
|---|---|---|---|
| `prompt.user` | `emerald` | `#29CA59` | Emerald |
| `prompt.root` | `magenta` | `#F648A5` | Magenta |
| `prompt.at` | `@text_muted` | `#8284A6` | text muted |
| `prompt.host` | `aqua` | `#15CFCF` | Aqua |
| `prompt.sep` | `@text_muted` | `#8284A6` | text muted |
| `prompt.dir` | `sapphire` | `#4F94F9` | Sapphire |
| `prompt.dir_leaf` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `prompt.dir_sep` | `@text_muted` | `#8284A6` | text muted |
| `prompt.branch` | `violet` | `#9877FC` | Violet |
| `prompt.ok` | `violet.bright` | `#A891FD` | Violet Bright |
| `prompt.fail` | `magenta` | `#F648A5` | Magenta |
| `prompt.duration` | `@text_muted` | `#8284A6` | text muted |
| `prompt.jobs` | `violet` | `#9877FC` | Violet |
| `prompt.venv` | `mint` | `#22DEA1` | Mint |
| `prompt.git_added` | `emerald` | `#29CA59` | Emerald |
| `prompt.git_modified` | `amethyst` | `#DA5DED` | Amethyst |
| `prompt.git_deleted` | `magenta` | `#F648A5` | Magenta |
| `prompt.git_untracked` | `@text_secondary` | `#A0A4C3` | text secondary |
| `prompt.git_conflict` | `magenta.bright` | `#FD6EB0` | Magenta Bright |
| `prompt.git_ahead` | `cyan` | `#23BBF8` | Cyan |
| `prompt.git_behind` | `cyan` | `#23BBF8` | Cyan |
| `prompt.exit_code` | `magenta` | `#F648A5` | Magenta |
| `prompt.repo` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `prompt.git_state` | `amethyst.bright` | `#E877F9` | Amethyst Bright |
| `prompt.git_stash` | `@text_muted` | `#8284A6` | text muted |
| `prompt.readonly` | `amethyst` | `#DA5DED` | Amethyst |
| `prompt.label` | `@text_muted` | `#8284A6` | text muted |

### Files & Tree (LS_COLORS)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `files.directory` | `sapphire` | `#4F94F9` | Sapphire |
| `files.writable_dir` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `files.executable` | `emerald` | `#29CA59` | Emerald |
| `files.config` | `amethyst` | `#DA5DED` | Amethyst |
| `files.archive` | `magenta` | `#F648A5` | Magenta |
| `files.media` | `violet` | `#9877FC` | Violet |
| `files.symlink` | `cyan` | `#23BBF8` | Cyan |
| `files.broken` | `magenta` | `#F648A5` | Magenta |
| `files.regular` | `@text_primary` | `#BCC1DD` | text primary |
| `files.log` | `aqua` | `#15CFCF` | Aqua |
| `files.connector` | `@text_disabled` | `#565672` | text disabled |
| `files.special` | `violet.bright` | `#A891FD` | Violet Bright |
| `files.alert_bg` | `~diff_del_bg` | `#310E21` | diff del bg |
| `files.alert_fg` | `magenta.bright` | `#FD6EB0` | Magenta Bright |

### bat Syntax

| Role | Reference | HEX | Label |
|---|---|---|---|
| `syntax.keyword` | `magenta` | `#F648A5` | Magenta |
| `syntax.function` | `aqua.bright` | `#1BE4DF` | Aqua Bright |
| `syntax.class` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `syntax.string` | `mint` | `#22DEA1` | Mint |
| `syntax.number` | `violet.bright` | `#A891FD` | Violet Bright |
| `syntax.constant` | `violet.bright` | `#A891FD` | Violet Bright |
| `syntax.decorator` | `amethyst` | `#DA5DED` | Amethyst |
| `syntax.punctuation` | `@text_secondary` | `#A0A4C3` | text secondary |
| `syntax.text` | `@text_primary` | `#BCC1DD` | text primary |
| `syntax.comment` | `@text_muted` | `#8284A6` | text muted |
| `syntax.invalid` | `magenta.bright` | `#FD6EB0` | Magenta Bright |
| `syntax.heading` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `syntax.link` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `syntax.raw` | `mint` | `#22DEA1` | Mint |
| `syntax.escape` | `cyan` | `#23BBF8` | Cyan |
| `syntax.line_highlight` | `@surface` | `#161525` | surface |
| `syntax.gutter` | `@gutter` | `#8282A7` | gutter |
| `syntax.selection` | `@selection` | `#342361` | selection |

### Git

| Role | Reference | HEX | Label |
|---|---|---|---|
| `git.diff_meta` | `sapphire` | `#4F94F9` | Sapphire |
| `git.diff_frag` | `violet` | `#9877FC` | Violet |
| `git.diff_func` | `aqua` | `#15CFCF` | Aqua |
| `git.diff_commit` | `amethyst` | `#DA5DED` | Amethyst |
| `git.old_fg` | `magenta.bright` | `#FD6EB0` | Magenta Bright |
| `git.old_bg` | `~diff_del_bg` | `#310E21` | diff del bg |
| `git.new_fg` | `emerald.bright` | `#3ADF61` | Emerald Bright |
| `git.new_bg` | `~diff_add_bg` | `#082812` | diff add bg |
| `git.added` | `emerald` | `#29CA59` | Emerald |
| `git.deleted` | `magenta` | `#F648A5` | Magenta |
| `git.modified` | `amethyst` | `#DA5DED` | Amethyst |
| `git.untracked` | `cyan` | `#23BBF8` | Cyan |
| `git.branch` | `violet` | `#9877FC` | Violet |
| `git.branch_current` | `violet.bright` | `#A891FD` | Violet Bright |
| `git.branch_remote` | `sapphire` | `#4F94F9` | Sapphire |
| `git.path` | `cyan` | `#23BBF8` | Cyan |
| `git.header` | `@text_secondary` | `#A0A4C3` | text secondary |
| `git.error` | `magenta` | `#F648A5` | Magenta |
| `git.warning` | `amethyst.bright` | `#E877F9` | Amethyst Bright |
| `git.hint` | `@text_muted` | `#8284A6` | text muted |
| `git.tag` | `amethyst` | `#DA5DED` | Amethyst |
| `git.head` | `cyan.bright` | `#5CCDFD` | Cyan Bright |

### tmux

| Role | Reference | HEX | Label |
|---|---|---|---|
| `tmux.status_bg` | `@canvas` | `#000000` | canvas |
| `tmux.status_fg` | `@text_primary` | `#BCC1DD` | text primary |
| `tmux.window_inactive_fg` | `@text_secondary` | `#A0A4C3` | text secondary |
| `tmux.window_active_fg` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `tmux.window_active_bg` | `@surface` | `#161525` | surface |
| `tmux.window_activity_fg` | `amethyst.bright` | `#E877F9` | Amethyst Bright |
| `tmux.window_bell_fg` | `magenta.bright` | `#FD6EB0` | Magenta Bright |
| `tmux.border` | `@border` | `#2C2B42` | border |
| `tmux.border_active` | `@text_disabled` | `#565672` | text disabled |
| `tmux.message_fg` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `tmux.message_bg` | `@surface` | `#161525` | surface |
| `tmux.prefix` | `amethyst.bright` | `#E877F9` | Amethyst Bright |
| `tmux.mode` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `tmux.clock` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `tmux.right_time` | `@text_secondary` | `#A0A4C3` | text secondary |
| `tmux.right_host` | `aqua` | `#15CFCF` | Aqua |
| `tmux.window_index` | `@text_muted` | `#8284A6` | text muted |
| `tmux.session` | `violet.bright` | `#A891FD` | Violet Bright |

### grep & ripgrep

| Role | Reference | HEX | Label |
|---|---|---|---|
| `grep.match_bg` | `@search_current` | `#0D515C` | search current |
| `grep.match_fg` | `@text_match` | `#B4F3FD` | text match |
| `grep.filename` | `cyan` | `#23BBF8` | Cyan |
| `grep.line_number` | `sapphire` | `#4F94F9` | Sapphire |
| `grep.separator` | `@text_muted` | `#8284A6` | text muted |

### less / man

| Role | Reference | HEX | Label |
|---|---|---|---|
| `less.bold` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `less.underline` | `mint` | `#22DEA1` | Mint |
| `less.standout_fg` | `@text_match` | `#B4F3FD` | text match |
| `less.standout_bg` | `@search_current` | `#0D515C` | search current |

### Selection

| Role | Reference | HEX | Label |
|---|---|---|---|
| `selection.fg` | `@text_intense` | `#D9DFF4` | text intense |
| `selection.bg` | `@selection` | `#342361` | selection |

### Search

| Role | Reference | HEX | Label |
|---|---|---|---|
| `search.fg` | `@text_intense` | `#D9DFF4` | text intense |
| `search.bg` | `@search` | `#0F2A52` | search |
| `search.current_fg` | `@text_match` | `#B4F3FD` | text match |
| `search.current_bg` | `@search_current` | `#0D515C` | search current |

### Readline

| Role | Reference | HEX | Label |
|---|---|---|---|
| `readline.completion_prefix` | `cyan.bright` | `#5CCDFD` | Cyan Bright |

### fastfetch

| Role | Reference | HEX | Label |
|---|---|---|---|
| `fastfetch.keys` | `sapphire` | `#4F94F9` | Sapphire |
| `fastfetch.title` | `emerald` | `#29CA59` | Emerald |
| `fastfetch.separator` | `@text_muted` | `#8284A6` | text muted |
| `fastfetch.output` | `@text_primary` | `#BCC1DD` | text primary |

### Konsole

| Role | Reference | HEX | Label |
|---|---|---|---|
| `konsole.foreground` | `@text_primary` | `#BCC1DD` | text primary |
| `konsole.foreground_intense` | `@text_intense` | `#D9DFF4` | text intense |
| `konsole.background` | `@canvas` | `#000000` | canvas |
| `konsole.background_intense` | `@canvas` | `#000000` | canvas |
| `konsole.cursor` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `konsole.cursor_text` | `@canvas` | `#000000` | canvas |

### Editor Syntax (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `code.text` | `@text_primary` | `#BCC1DD` | text primary |
| `code.emphasis` | `@text_intense` | `#D9DFF4` | text intense |
| `code.keyword` | `magenta.normal` | `#F648A5` | Magenta |
| `code.self` | `magenta.normal` | `#F648A5` | Magenta |
| `code.type` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `code.type_builtin` | `sapphire.normal` | `#4F94F9` | Sapphire |
| `code.namespace` | `@text_secondary` | `#A0A4C3` | text secondary |
| `code.function` | `aqua.bright` | `#1BE4DF` | Aqua Bright |
| `code.function_builtin` | `aqua.normal` | `#15CFCF` | Aqua |
| `code.string` | `mint.normal` | `#22DEA1` | Mint |
| `code.string_alt` | `cyan.normal` | `#23BBF8` | Cyan |
| `code.escape` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `code.number` | `violet.bright` | `#A891FD` | Violet Bright |
| `code.constant` | `violet.bright` | `#A891FD` | Violet Bright |
| `code.constant_builtin` | `violet.normal` | `#9877FC` | Violet |
| `code.annotation` | `amethyst.normal` | `#DA5DED` | Amethyst |
| `code.property` | `@text_primary` | `#BCC1DD` | text primary |
| `code.operator` | `@text_secondary` | `#A0A4C3` | text secondary |
| `code.punctuation` | `@text_secondary` | `#A0A4C3` | text secondary |
| `code.comment` | `@text_muted` | `#8284A6` | text muted |
| `code.heading` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `code.link` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `code.tag` | `magenta.normal` | `#F648A5` | Magenta |
| `code.hint` | `@text_muted` | `#8284A6` | text muted |

### Diagnostics & Status

| Role | Reference | HEX | Label |
|---|---|---|---|
| `status.error` | `magenta.bright` | `#FD6EB0` | Magenta Bright |
| `status.warning` | `amethyst.bright` | `#E877F9` | Amethyst Bright |
| `status.info` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
| `status.success` | `emerald.bright` | `#3ADF61` | Emerald Bright |
| `status.hint` | `@text_muted` | `#8284A6` | text muted |

### Workspace Chrome (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `ui.text` | `@text_primary` | `#BCC1DD` | text primary |
| `ui.text_muted` | `@text_secondary` | `#A0A4C3` | text secondary |
| `ui.text_subtle` | `@text_muted` | `#8284A6` | text muted |
| `ui.text_disabled` | `@text_disabled` | `#565672` | text disabled |
| `ui.accent` | `violet.bright` | `#A891FD` | Violet Bright |
| `ui.focus` | `violet.normal` | `#9877FC` | Violet |
| `ui.cursor` | `cyan.bright` | `#5CCDFD` | Cyan Bright |
| `ui.canvas` | `@canvas` | `#000000` | canvas |
| `ui.chrome` | `@surface_dim` | `#0D0D19` | surface dim |
| `ui.elevated` | `@surface` | `#161525` | surface |
| `ui.hover` | `@surface_hover` | `#1F1E32` | surface hover |
| `ui.selected` | `@selection` | `#342361` | selection |

### jq

| Role | Reference | HEX | Label |
|---|---|---|---|
| `jq.null` | `@text_muted` | `#8284A6` | text muted |
| `jq.boolean` | `violet.bright` | `#A891FD` | Violet Bright |
| `jq.number` | `violet.bright` | `#A891FD` | Violet Bright |
| `jq.string` | `mint` | `#22DEA1` | Mint |
| `jq.punctuation` | `@text_secondary` | `#A0A4C3` | text secondary |
| `jq.key` | `sapphire.bright` | `#69A9FD` | Sapphire Bright |
