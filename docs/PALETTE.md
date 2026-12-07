# Facet Dusk — Palette Reference

Generated from `palette/facet-dusk.json`. Contrasts are WCAG 2.1 ratios against `#000000`. OKLCH columns list perceived lightness, chroma, and hue in degrees.

## Chromatic Families

| Family | Normal | OKLCH | Contrast | Bright | OKLCH | Contrast | Faint | Contrast |
|---|---|---|---|---|---|---|---|---|
| Magenta | `#F64DA6` | 0.680 0.219 352 | 6.53:1 | `#FB87B9` | 0.765 0.151 354 | 9.27:1 | `#C53E85` | 4.40:1 |
| Amethyst | `#DA67EC` | 0.701 0.215 322 | 7.13:1 | `#EB91F9` | 0.785 0.170 322 | 9.95:1 | `#AE52BD` | 4.74:1 |
| Violet | `#987AF7` | 0.665 0.180 292 | 6.46:1 | `#B19FFB` | 0.754 0.131 292 | 9.22:1 | `#7A62C6` | 4.39:1 |
| Sapphire | `#5698F8` | 0.681 0.158 258 | 7.24:1 | `#88B8FA` | 0.774 0.108 257 | 10.28:1 | `#457AC6` | 4.85:1 |
| Cyan | `#35BEF7` | 0.755 0.139 231 | 9.86:1 | `#85D9FE` | 0.845 0.097 228 | 13.35:1 | `#2A98C6` | 6.41:1 |
| Aqua | `#2AD3D5` | 0.789 0.128 196 | 11.38:1 | `#48EDEC` | 0.864 0.132 194 | 14.60:1 | `#22A9AA` | 7.32:1 |
| Mint | `#39E8A5` | 0.829 0.168 162 | 13.26:1 | `#56FBB1` | 0.884 0.172 160 | 15.83:1 | `#2EBA84` | 8.47:1 |
| Emerald | `#3ACC61` | 0.746 0.192 148 | 9.99:1 | `#51E66F` | 0.820 0.205 147 | 12.90:1 | `#2EA34E` | 6.47:1 |

## Foundation Tokens

| Token | HEX | OKLCH | Contrast | Purpose |
|---|---|---|---|---|
| `canvas` | `#000000` | 0.000 0.000 0 | 1.00:1 | Pure-black terminal and editor background |
| `surface_dim` | `#0D0D19` | 0.166 0.025 283 | 1.09:1 | Chrome and secondary panels |
| `surface` | `#161525` | 0.205 0.032 286 | 1.17:1 | Elevated overlays, active line, the active tmux window |
| `surface_hover` | `#1F1E32` | 0.246 0.038 286 | 1.29:1 | Hover state on rows, buttons, and list items |
| `selection` | `#3B2A69` | 0.341 0.106 292 | 1.72:1 | Violet text and item selection background |
| `search` | `#112D55` | 0.300 0.080 258 | 1.53:1 | Sapphire secondary search-match background |
| `search_current` | `#0D515C` | 0.401 0.065 212 | 2.35:1 | Deep cyan band for the active match in grep, ripgrep, less, and editors |
| `text_match` | `#B4F3FD` | 0.925 0.064 208 | 17.18:1 | Glacial cyan text on the active search band |
| `border_subtle` | `#1C1C2C` | 0.234 0.031 284 | 1.25:1 | Indent guides, wrap guides, quiet hairlines |
| `border` | `#2C2B42` | 0.301 0.041 286 | 1.53:1 | Quiet pane and panel dividers; ANSI 0 so black backgrounds read as a raised panel |
| `frame` | `#6D54B7` | 0.521 0.150 292 | 3.60:1 | Structural violet for focus, the active pane border, and UI component outlines |
| `gutter` | `#8281A9` | 0.619 0.060 286 | 5.66:1 | Line numbers in editors and bat |
| `text_disabled` | `#575871` | 0.469 0.040 283 | 3.04:1 | Disabled controls and invisible-whitespace markers |
| `text_muted` | `#8588A6` | 0.635 0.045 281 | 6.07:1 | Comments, separators, hints (ANSI 8) |
| `text_secondary` | `#AEB3CC` | 0.771 0.036 277 | 10.12:1 | Operators, punctuation, Git headers, inactive tmux windows |
| `text_primary` | `#D1D5E8` | 0.876 0.026 276 | 14.39:1 | Cool near-white body text for terminals, consoles, and editors (ANSI 7) |
| `text_intense` | `#EBF0FD` | 0.955 0.018 269 | 18.41:1 | Bold and selected text, active titles (ANSI 15); tinted, never pure white |

## ANSI 16 Slots

| ANSI | Slot | Reference | HEX | Identity |
|---|---|---|---|---|
| 0 | Black | `@border` | `#2C2B42` | border |
| 1 | Red | `magenta.normal` | `#F64DA6` | Magenta |
| 2 | Green | `emerald.normal` | `#3ACC61` | Emerald |
| 3 | Yellow | `amethyst.normal` | `#DA67EC` | Amethyst |
| 4 | Blue | `sapphire.normal` | `#5698F8` | Sapphire |
| 5 | Magenta | `violet.normal` | `#987AF7` | Violet |
| 6 | Cyan | `cyan.normal` | `#35BEF7` | Cyan |
| 7 | White | `@text_primary` | `#D1D5E8` | text primary |
| 8 | Bright Black | `@text_muted` | `#8588A6` | text muted |
| 9 | Bright Red | `magenta.bright` | `#FB87B9` | Magenta Bright |
| 10 | Bright Green | `emerald.bright` | `#51E66F` | Emerald Bright |
| 11 | Bright Yellow | `amethyst.bright` | `#EB91F9` | Amethyst Bright |
| 12 | Bright Blue | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| 13 | Bright Magenta | `violet.bright` | `#B19FFB` | Violet Bright |
| 14 | Bright Cyan | `cyan.bright` | `#85D9FE` | Cyan Bright |
| 15 | Bright White | `@text_intense` | `#EBF0FD` | text intense |

## Derived Surface Tints

| Token | HEX | Recipe | Purpose |
|---|---|---|---|
| `diff_add_bg` | `#0C2913` | 20% `emerald.normal` into `canvas` | Added-line diff background band |
| `diff_del_bg` | `#310F21` | 20% `magenta.normal` into `canvas` | Removed-line diff background band and setuid alerts |
| `warning_bg` | `#2C152F` | 20% `amethyst.normal` into `canvas` | Modified/warning surface tint |
| `info_bg` | `#111E32` | 20% `sapphire.normal` into `canvas` | Informational, debugger active line, and incoming merge band |
| `renamed_bg` | `#0B2631` | 20% `cyan.normal` into `canvas` | Renamed-file surface tint |
| `hint_bg` | `#0F0C19` | 10% `violet.normal` into `canvas` | Inlay-hint and hint-diagnostic surface tint |

## Semantic Roles

### Bash Prompt

| Role | Reference | HEX | Label |
|---|---|---|---|
| `prompt.user` | `emerald` | `#3ACC61` | Emerald |
| `prompt.root` | `magenta` | `#F64DA6` | Magenta |
| `prompt.at` | `@text_muted` | `#8588A6` | text muted |
| `prompt.host` | `aqua` | `#2AD3D5` | Aqua |
| `prompt.sep` | `@text_muted` | `#8588A6` | text muted |
| `prompt.dir` | `sapphire` | `#5698F8` | Sapphire |
| `prompt.dir_leaf` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `prompt.dir_sep` | `@text_muted` | `#8588A6` | text muted |
| `prompt.branch` | `violet` | `#987AF7` | Violet |
| `prompt.ok` | `violet.bright` | `#B19FFB` | Violet Bright |
| `prompt.fail` | `magenta` | `#F64DA6` | Magenta |
| `prompt.duration` | `@text_muted` | `#8588A6` | text muted |
| `prompt.jobs` | `violet` | `#987AF7` | Violet |
| `prompt.venv` | `mint` | `#39E8A5` | Mint |
| `prompt.git_added` | `emerald` | `#3ACC61` | Emerald |
| `prompt.git_modified` | `amethyst` | `#DA67EC` | Amethyst |
| `prompt.git_deleted` | `magenta` | `#F64DA6` | Magenta |
| `prompt.git_untracked` | `cyan` | `#35BEF7` | Cyan |
| `prompt.git_conflict` | `magenta.bright` | `#FB87B9` | Magenta Bright |
| `prompt.git_ahead` | `cyan` | `#35BEF7` | Cyan |
| `prompt.git_behind` | `amethyst` | `#DA67EC` | Amethyst |
| `prompt.exit_code` | `magenta` | `#F64DA6` | Magenta |

### Files & Tree (LS_COLORS)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `files.directory` | `sapphire` | `#5698F8` | Sapphire |
| `files.writable_dir` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `files.executable` | `emerald` | `#3ACC61` | Emerald |
| `files.config` | `amethyst` | `#DA67EC` | Amethyst |
| `files.archive` | `magenta` | `#F64DA6` | Magenta |
| `files.media` | `violet` | `#987AF7` | Violet |
| `files.symlink` | `cyan` | `#35BEF7` | Cyan |
| `files.broken` | `magenta` | `#F64DA6` | Magenta |
| `files.regular` | `@text_primary` | `#D1D5E8` | text primary |
| `files.log` | `aqua` | `#2AD3D5` | Aqua |
| `files.connector` | `@text_disabled` | `#575871` | text disabled |
| `files.special` | `violet.bright` | `#B19FFB` | Violet Bright |
| `files.alert_bg` | `~diff_del_bg` | `#310F21` | diff del bg |
| `files.alert_fg` | `magenta.bright` | `#FB87B9` | Magenta Bright |

### bat Syntax

| Role | Reference | HEX | Label |
|---|---|---|---|
| `syntax.keyword` | `magenta` | `#F64DA6` | Magenta |
| `syntax.function` | `aqua.bright` | `#48EDEC` | Aqua Bright |
| `syntax.class` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `syntax.string` | `mint` | `#39E8A5` | Mint |
| `syntax.number` | `violet.bright` | `#B19FFB` | Violet Bright |
| `syntax.constant` | `violet.bright` | `#B19FFB` | Violet Bright |
| `syntax.decorator` | `amethyst` | `#DA67EC` | Amethyst |
| `syntax.punctuation` | `@text_secondary` | `#AEB3CC` | text secondary |
| `syntax.text` | `@text_primary` | `#D1D5E8` | text primary |
| `syntax.comment` | `@text_muted` | `#8588A6` | text muted |
| `syntax.invalid` | `magenta.bright` | `#FB87B9` | Magenta Bright |
| `syntax.heading` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `syntax.link` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `syntax.raw` | `mint` | `#39E8A5` | Mint |
| `syntax.escape` | `cyan` | `#35BEF7` | Cyan |
| `syntax.line_highlight` | `@surface` | `#161525` | surface |
| `syntax.gutter` | `@gutter` | `#8281A9` | gutter |
| `syntax.selection` | `@selection` | `#3B2A69` | selection |

### Git

| Role | Reference | HEX | Label |
|---|---|---|---|
| `git.diff_meta` | `sapphire` | `#5698F8` | Sapphire |
| `git.diff_frag` | `violet` | `#987AF7` | Violet |
| `git.diff_func` | `aqua` | `#2AD3D5` | Aqua |
| `git.diff_commit` | `amethyst` | `#DA67EC` | Amethyst |
| `git.old_fg` | `magenta.bright` | `#FB87B9` | Magenta Bright |
| `git.old_bg` | `~diff_del_bg` | `#310F21` | diff del bg |
| `git.new_fg` | `emerald.bright` | `#51E66F` | Emerald Bright |
| `git.new_bg` | `~diff_add_bg` | `#0C2913` | diff add bg |
| `git.added` | `emerald` | `#3ACC61` | Emerald |
| `git.deleted` | `magenta` | `#F64DA6` | Magenta |
| `git.modified` | `amethyst` | `#DA67EC` | Amethyst |
| `git.untracked` | `cyan` | `#35BEF7` | Cyan |
| `git.branch` | `violet` | `#987AF7` | Violet |
| `git.branch_current` | `violet.bright` | `#B19FFB` | Violet Bright |
| `git.branch_remote` | `sapphire` | `#5698F8` | Sapphire |
| `git.path` | `cyan` | `#35BEF7` | Cyan |
| `git.header` | `@text_secondary` | `#AEB3CC` | text secondary |
| `git.error` | `magenta` | `#F64DA6` | Magenta |
| `git.warning` | `amethyst.bright` | `#EB91F9` | Amethyst Bright |
| `git.hint` | `@text_muted` | `#8588A6` | text muted |
| `git.tag` | `amethyst` | `#DA67EC` | Amethyst |
| `git.head` | `cyan.bright` | `#85D9FE` | Cyan Bright |

### tmux

| Role | Reference | HEX | Label |
|---|---|---|---|
| `tmux.status_bg` | `@canvas` | `#000000` | canvas |
| `tmux.status_fg` | `@text_primary` | `#D1D5E8` | text primary |
| `tmux.window_inactive_fg` | `@text_secondary` | `#AEB3CC` | text secondary |
| `tmux.window_active_fg` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `tmux.window_active_bg` | `@surface` | `#161525` | surface |
| `tmux.window_activity_fg` | `amethyst.bright` | `#EB91F9` | Amethyst Bright |
| `tmux.window_bell_fg` | `magenta.bright` | `#FB87B9` | Magenta Bright |
| `tmux.border` | `@border` | `#2C2B42` | border |
| `tmux.border_active` | `@text_disabled` | `#575871` | text disabled |
| `tmux.message_fg` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `tmux.message_bg` | `@surface` | `#161525` | surface |
| `tmux.session_dot` | `emerald.bright` | `#51E66F` | Emerald Bright |
| `tmux.prefix` | `amethyst.bright` | `#EB91F9` | Amethyst Bright |
| `tmux.mode` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `tmux.clock` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `tmux.right_time` | `@text_secondary` | `#AEB3CC` | text secondary |
| `tmux.right_host` | `aqua` | `#2AD3D5` | Aqua |

### grep & ripgrep

| Role | Reference | HEX | Label |
|---|---|---|---|
| `grep.match_bg` | `@search_current` | `#0D515C` | search current |
| `grep.match_fg` | `@text_match` | `#B4F3FD` | text match |
| `grep.filename` | `cyan` | `#35BEF7` | Cyan |
| `grep.line_number` | `sapphire` | `#5698F8` | Sapphire |
| `grep.separator` | `@text_muted` | `#8588A6` | text muted |

### less / man

| Role | Reference | HEX | Label |
|---|---|---|---|
| `less.bold` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `less.underline` | `mint` | `#39E8A5` | Mint |
| `less.standout_fg` | `@text_match` | `#B4F3FD` | text match |
| `less.standout_bg` | `@search_current` | `#0D515C` | search current |

### Selection

| Role | Reference | HEX | Label |
|---|---|---|---|
| `selection.fg` | `@text_intense` | `#EBF0FD` | text intense |
| `selection.bg` | `@selection` | `#3B2A69` | selection |

### Search

| Role | Reference | HEX | Label |
|---|---|---|---|
| `search.fg` | `@text_intense` | `#EBF0FD` | text intense |
| `search.bg` | `@search` | `#112D55` | search |
| `search.current_fg` | `@text_match` | `#B4F3FD` | text match |
| `search.current_bg` | `@search_current` | `#0D515C` | search current |

### Readline

| Role | Reference | HEX | Label |
|---|---|---|---|
| `readline.completion_prefix` | `cyan.bright` | `#85D9FE` | Cyan Bright |

### fastfetch

| Role | Reference | HEX | Label |
|---|---|---|---|
| `fastfetch.keys` | `sapphire` | `#5698F8` | Sapphire |
| `fastfetch.title` | `emerald` | `#3ACC61` | Emerald |
| `fastfetch.separator` | `@text_muted` | `#8588A6` | text muted |
| `fastfetch.output` | `@text_primary` | `#D1D5E8` | text primary |

### Konsole

| Role | Reference | HEX | Label |
|---|---|---|---|
| `konsole.foreground` | `@text_primary` | `#D1D5E8` | text primary |
| `konsole.foreground_intense` | `@text_intense` | `#EBF0FD` | text intense |
| `konsole.background` | `@canvas` | `#000000` | canvas |
| `konsole.background_intense` | `@canvas` | `#000000` | canvas |
| `konsole.cursor` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `konsole.cursor_text` | `@canvas` | `#000000` | canvas |

### Editor Syntax (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `code.text` | `@text_primary` | `#D1D5E8` | text primary |
| `code.emphasis` | `@text_intense` | `#EBF0FD` | text intense |
| `code.keyword` | `magenta.normal` | `#F64DA6` | Magenta |
| `code.self` | `magenta.normal` | `#F64DA6` | Magenta |
| `code.type` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `code.type_builtin` | `sapphire.normal` | `#5698F8` | Sapphire |
| `code.namespace` | `@text_secondary` | `#AEB3CC` | text secondary |
| `code.function` | `aqua.bright` | `#48EDEC` | Aqua Bright |
| `code.function_builtin` | `aqua.normal` | `#2AD3D5` | Aqua |
| `code.string` | `mint.normal` | `#39E8A5` | Mint |
| `code.string_alt` | `cyan.normal` | `#35BEF7` | Cyan |
| `code.escape` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `code.number` | `violet.bright` | `#B19FFB` | Violet Bright |
| `code.constant` | `violet.bright` | `#B19FFB` | Violet Bright |
| `code.constant_builtin` | `violet.normal` | `#987AF7` | Violet |
| `code.annotation` | `amethyst.normal` | `#DA67EC` | Amethyst |
| `code.property` | `@text_primary` | `#D1D5E8` | text primary |
| `code.operator` | `@text_secondary` | `#AEB3CC` | text secondary |
| `code.punctuation` | `@text_secondary` | `#AEB3CC` | text secondary |
| `code.comment` | `@text_muted` | `#8588A6` | text muted |
| `code.heading` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `code.link` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `code.tag` | `magenta.normal` | `#F64DA6` | Magenta |
| `code.hint` | `@text_muted` | `#8588A6` | text muted |

### Diagnostics & Status

| Role | Reference | HEX | Label |
|---|---|---|---|
| `status.error` | `magenta.bright` | `#FB87B9` | Magenta Bright |
| `status.warning` | `amethyst.bright` | `#EB91F9` | Amethyst Bright |
| `status.info` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
| `status.success` | `emerald.bright` | `#51E66F` | Emerald Bright |
| `status.hint` | `@text_muted` | `#8588A6` | text muted |

### Workspace Chrome (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `ui.text` | `@text_primary` | `#D1D5E8` | text primary |
| `ui.text_muted` | `@text_secondary` | `#AEB3CC` | text secondary |
| `ui.text_subtle` | `@text_muted` | `#8588A6` | text muted |
| `ui.text_disabled` | `@text_disabled` | `#575871` | text disabled |
| `ui.accent` | `violet.bright` | `#B19FFB` | Violet Bright |
| `ui.focus` | `violet.normal` | `#987AF7` | Violet |
| `ui.cursor` | `cyan.bright` | `#85D9FE` | Cyan Bright |
| `ui.canvas` | `@canvas` | `#000000` | canvas |
| `ui.chrome` | `@surface_dim` | `#0D0D19` | surface dim |
| `ui.elevated` | `@surface` | `#161525` | surface |
| `ui.hover` | `@surface_hover` | `#1F1E32` | surface hover |
| `ui.selected` | `@selection` | `#3B2A69` | selection |

### jq

| Role | Reference | HEX | Label |
|---|---|---|---|
| `jq.null` | `@text_muted` | `#8588A6` | text muted |
| `jq.boolean` | `violet.bright` | `#B19FFB` | Violet Bright |
| `jq.number` | `violet.bright` | `#B19FFB` | Violet Bright |
| `jq.string` | `mint` | `#39E8A5` | Mint |
| `jq.punctuation` | `@text_secondary` | `#AEB3CC` | text secondary |
| `jq.key` | `sapphire.bright` | `#88B8FA` | Sapphire Bright |
