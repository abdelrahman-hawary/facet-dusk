# Facet Dusk — Palette Reference

Generated from `palette/facet-dusk.json`. Contrasts are WCAG 2.1 ratios against `#0E0D1C`. OKLCH columns list perceived lightness, chroma, and hue in degrees.

## Chromatic Families

| Family | Normal | OKLCH | Contrast | Bright | OKLCH | Contrast | Faint | Contrast |
|---|---|---|---|---|---|---|---|---|
| Magenta | `#ED5C9E` | 0.680 0.189 355 | 6.06:1 | `#F88DB9` | 0.770 0.138 355 | 8.69:1 | `#C04C84` | 4.22:1 |
| Amethyst | `#D57EE9` | 0.725 0.174 320 | 7.31:1 | `#E9A2F9` | 0.810 0.141 320 | 10.06:1 | `#AD67C0` | 5.01:1 |
| Violet | `#9D84F5` | 0.685 0.163 292 | 6.45:1 | `#B9AAF8` | 0.779 0.111 292 | 9.30:1 | `#806CCA` | 4.50:1 |
| Sapphire | `#5AA1F6` | 0.700 0.145 254 | 7.19:1 | `#8FBEF8` | 0.790 0.097 254 | 9.96:1 | `#4B83CA` | 4.94:1 |
| Cyan | `#5BCBF8` | 0.795 0.119 228 | 10.38:1 | `#88DBFD` | 0.851 0.094 226 | 12.44:1 | `#4CA5CC` | 6.92:1 |
| Aqua | `#38C3BC` | 0.744 0.115 190 | 8.87:1 | `#56E2DA` | 0.836 0.120 190 | 12.16:1 | `#309F9C` | 6.01:1 |
| Mint | `#57DCAE` | 0.809 0.135 167 | 11.21:1 | `#7CF2C6` | 0.880 0.125 167 | 14.07:1 | `#48B391` | 7.44:1 |
| Emerald | `#41C36A` | 0.726 0.170 150 | 8.45:1 | `#66DE86` | 0.810 0.165 150 | 11.31:1 | `#379F5A` | 5.74:1 |

## Foundation Tokens

| Token | HEX | OKLCH | Contrast | Purpose |
|---|---|---|---|---|
| `canvas` | `#0E0D1C` | 0.169 0.031 286 | 1.00:1 | Deep indigo-violet terminal and editor background, lifted off black to curb halation |
| `surface_dim` | `#141326` | 0.199 0.038 285 | 1.05:1 | Chrome, tmux status bar, secondary panels |
| `surface` | `#1C1A31` | 0.232 0.044 286 | 1.14:1 | Elevated overlays, active line, active tmux window |
| `surface_hover` | `#24213F` | 0.267 0.055 287 | 1.25:1 | Hover state on rows, buttons, and list items |
| `selection` | `#392C60` | 0.336 0.089 292 | 1.56:1 | Amethyst-indigo text and item selection background |
| `search` | `#192F4F` | 0.305 0.065 258 | 1.43:1 | Sapphire secondary search-match background |
| `search_current` | `#0A4C5B` | 0.386 0.065 218 | 2.01:1 | Deep cyan band for the active match in grep, ripgrep, less, and editors |
| `text_match` | `#A4EEFA` | 0.905 0.075 209 | 14.81:1 | Glacial cyan text on the active search band |
| `border_subtle` | `#23213A` | 0.263 0.046 286 | 1.24:1 | Indent guides, wrap guides, quiet hairlines |
| `border` | `#322E50` | 0.322 0.060 288 | 1.50:1 | Pane and panel dividers; ANSI 0 so black backgrounds read as a raised panel |
| `frame` | `#6A54A4` | 0.506 0.124 294 | 3.13:1 | Structural violet for the prompt frame, tree connectors, and inactive pane borders |
| `gutter` | `#7F83BC` | 0.629 0.086 281 | 5.38:1 | Line numbers in editors and bat |
| `text_disabled` | `#575782` | 0.475 0.069 283 | 2.83:1 | Disabled controls and invisible-whitespace markers |
| `text_muted` | `#858AC2` | 0.651 0.084 280 | 5.87:1 | Comments, separators, hints (ANSI 8) |
| `text_secondary` | `#9CABE1` | 0.749 0.080 272 | 8.53:1 | Operators, punctuation, Git headers, inactive tmux windows |
| `text_primary` | `#BBC7F0` | 0.834 0.059 272 | 11.47:1 | Periwinkle body text for terminals, consoles, and editors (ANSI 7) |
| `text_intense` | `#D3DDFD` | 0.900 0.045 272 | 14.21:1 | Bold and selected text, active titles (ANSI 15); tinted, never pure white |

## ANSI 16 Slots

| ANSI | Slot | Reference | HEX | Identity |
|---|---|---|---|---|
| 0 | Black | `@border` | `#322E50` | border |
| 1 | Red | `magenta.normal` | `#ED5C9E` | Magenta |
| 2 | Green | `emerald.normal` | `#41C36A` | Emerald |
| 3 | Yellow | `amethyst.normal` | `#D57EE9` | Amethyst |
| 4 | Blue | `sapphire.normal` | `#5AA1F6` | Sapphire |
| 5 | Magenta | `violet.normal` | `#9D84F5` | Violet |
| 6 | Cyan | `cyan.normal` | `#5BCBF8` | Cyan |
| 7 | White | `@text_primary` | `#BBC7F0` | text primary |
| 8 | Bright Black | `@text_muted` | `#858AC2` | text muted |
| 9 | Bright Red | `magenta.bright` | `#F88DB9` | Magenta Bright |
| 10 | Bright Green | `emerald.bright` | `#66DE86` | Emerald Bright |
| 11 | Bright Yellow | `amethyst.bright` | `#E9A2F9` | Amethyst Bright |
| 12 | Bright Blue | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| 13 | Bright Magenta | `violet.bright` | `#B9AAF8` | Violet Bright |
| 14 | Bright Cyan | `cyan.bright` | `#88DBFD` | Cyan Bright |
| 15 | Bright White | `@text_intense` | `#D3DDFD` | text intense |

## Derived Surface Tints

| Token | HEX | Recipe | Purpose |
|---|---|---|---|
| `diff_add_bg` | `#18312C` | 20% `emerald.normal` into `canvas` | Added-line diff background band |
| `diff_del_bg` | `#3B1D36` | 20% `magenta.normal` into `canvas` | Removed-line diff background band and setuid alerts |
| `warning_bg` | `#362445` | 20% `amethyst.normal` into `canvas` | Modified/warning surface tint |
| `info_bg` | `#1D2B48` | 20% `sapphire.normal` into `canvas` | Informational, debugger active line, and incoming merge band |
| `renamed_bg` | `#1D3348` | 20% `cyan.normal` into `canvas` | Renamed-file surface tint |
| `hint_bg` | `#1C1932` | 10% `violet.normal` into `canvas` | Inlay-hint and hint-diagnostic surface tint |

## Semantic Roles

### Bash Prompt

| Role | Reference | HEX | Label |
|---|---|---|---|
| `prompt.frame` | `@frame` | `#6A54A4` | frame |
| `prompt.user` | `emerald` | `#41C36A` | Emerald |
| `prompt.root` | `magenta` | `#ED5C9E` | Magenta |
| `prompt.at` | `@text_muted` | `#858AC2` | text muted |
| `prompt.host` | `aqua` | `#38C3BC` | Aqua |
| `prompt.sep` | `@text_muted` | `#858AC2` | text muted |
| `prompt.dir` | `sapphire` | `#5AA1F6` | Sapphire |
| `prompt.dir_leaf` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `prompt.dir_sep` | `@text_muted` | `#858AC2` | text muted |
| `prompt.branch` | `violet` | `#9D84F5` | Violet |
| `prompt.ok` | `emerald` | `#41C36A` | Emerald |
| `prompt.fail` | `magenta` | `#ED5C9E` | Magenta |
| `prompt.duration` | `@text_secondary` | `#9CABE1` | text secondary |
| `prompt.jobs` | `violet` | `#9D84F5` | Violet |
| `prompt.venv` | `mint` | `#57DCAE` | Mint |
| `prompt.git_added` | `emerald` | `#41C36A` | Emerald |
| `prompt.git_modified` | `amethyst` | `#D57EE9` | Amethyst |
| `prompt.git_deleted` | `magenta` | `#ED5C9E` | Magenta |
| `prompt.git_untracked` | `cyan` | `#5BCBF8` | Cyan |
| `prompt.git_conflict` | `magenta.bright` | `#F88DB9` | Magenta Bright |
| `prompt.git_ahead` | `cyan` | `#5BCBF8` | Cyan |
| `prompt.git_behind` | `amethyst` | `#D57EE9` | Amethyst |
| `prompt.exit_code` | `magenta` | `#ED5C9E` | Magenta |

### Files & Tree (LS_COLORS)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `files.directory` | `sapphire` | `#5AA1F6` | Sapphire |
| `files.writable_dir` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `files.executable` | `emerald` | `#41C36A` | Emerald |
| `files.config` | `amethyst` | `#D57EE9` | Amethyst |
| `files.archive` | `magenta` | `#ED5C9E` | Magenta |
| `files.media` | `violet` | `#9D84F5` | Violet |
| `files.symlink` | `cyan` | `#5BCBF8` | Cyan |
| `files.broken` | `magenta` | `#ED5C9E` | Magenta |
| `files.regular` | `@text_primary` | `#BBC7F0` | text primary |
| `files.log` | `aqua` | `#38C3BC` | Aqua |
| `files.connector` | `@frame` | `#6A54A4` | frame |
| `files.special` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `files.alert_bg` | `~diff_del_bg` | `#3B1D36` | diff del bg |
| `files.alert_fg` | `magenta.bright` | `#F88DB9` | Magenta Bright |

### bat Syntax

| Role | Reference | HEX | Label |
|---|---|---|---|
| `syntax.keyword` | `magenta` | `#ED5C9E` | Magenta |
| `syntax.function` | `aqua.bright` | `#56E2DA` | Aqua Bright |
| `syntax.class` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `syntax.string` | `mint` | `#57DCAE` | Mint |
| `syntax.number` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `syntax.constant` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `syntax.decorator` | `amethyst` | `#D57EE9` | Amethyst |
| `syntax.punctuation` | `@text_secondary` | `#9CABE1` | text secondary |
| `syntax.text` | `@text_primary` | `#BBC7F0` | text primary |
| `syntax.comment` | `@text_muted` | `#858AC2` | text muted |
| `syntax.invalid` | `magenta.bright` | `#F88DB9` | Magenta Bright |
| `syntax.heading` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `syntax.link` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `syntax.raw` | `mint` | `#57DCAE` | Mint |
| `syntax.escape` | `cyan` | `#5BCBF8` | Cyan |
| `syntax.line_highlight` | `@surface` | `#1C1A31` | surface |
| `syntax.gutter` | `@gutter` | `#7F83BC` | gutter |
| `syntax.selection` | `@selection` | `#392C60` | selection |

### Git

| Role | Reference | HEX | Label |
|---|---|---|---|
| `git.diff_meta` | `sapphire` | `#5AA1F6` | Sapphire |
| `git.diff_frag` | `violet` | `#9D84F5` | Violet |
| `git.diff_func` | `aqua` | `#38C3BC` | Aqua |
| `git.diff_commit` | `amethyst` | `#D57EE9` | Amethyst |
| `git.old_fg` | `magenta.bright` | `#F88DB9` | Magenta Bright |
| `git.old_bg` | `~diff_del_bg` | `#3B1D36` | diff del bg |
| `git.new_fg` | `emerald.bright` | `#66DE86` | Emerald Bright |
| `git.new_bg` | `~diff_add_bg` | `#18312C` | diff add bg |
| `git.added` | `emerald` | `#41C36A` | Emerald |
| `git.deleted` | `magenta` | `#ED5C9E` | Magenta |
| `git.modified` | `amethyst` | `#D57EE9` | Amethyst |
| `git.untracked` | `cyan` | `#5BCBF8` | Cyan |
| `git.branch` | `violet` | `#9D84F5` | Violet |
| `git.branch_current` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `git.branch_remote` | `sapphire` | `#5AA1F6` | Sapphire |
| `git.path` | `cyan` | `#5BCBF8` | Cyan |
| `git.header` | `@text_secondary` | `#9CABE1` | text secondary |
| `git.error` | `magenta` | `#ED5C9E` | Magenta |
| `git.warning` | `amethyst.bright` | `#E9A2F9` | Amethyst Bright |
| `git.hint` | `@text_muted` | `#858AC2` | text muted |
| `git.tag` | `amethyst` | `#D57EE9` | Amethyst |
| `git.head` | `cyan.bright` | `#88DBFD` | Cyan Bright |

### tmux

| Role | Reference | HEX | Label |
|---|---|---|---|
| `tmux.status_bg` | `@surface_dim` | `#141326` | surface dim |
| `tmux.status_fg` | `@text_primary` | `#BBC7F0` | text primary |
| `tmux.window_inactive_fg` | `@text_secondary` | `#9CABE1` | text secondary |
| `tmux.window_active_fg` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `tmux.window_active_bg` | `@surface` | `#1C1A31` | surface |
| `tmux.window_activity_fg` | `amethyst.bright` | `#E9A2F9` | Amethyst Bright |
| `tmux.window_bell_fg` | `magenta.bright` | `#F88DB9` | Magenta Bright |
| `tmux.border` | `@frame` | `#6A54A4` | frame |
| `tmux.border_active` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `tmux.message_fg` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `tmux.message_bg` | `@surface` | `#1C1A31` | surface |
| `tmux.session_dot` | `emerald.bright` | `#66DE86` | Emerald Bright |
| `tmux.prefix` | `amethyst.bright` | `#E9A2F9` | Amethyst Bright |
| `tmux.mode` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `tmux.clock` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `tmux.right_time` | `@text_secondary` | `#9CABE1` | text secondary |
| `tmux.right_host` | `aqua` | `#38C3BC` | Aqua |

### grep & ripgrep

| Role | Reference | HEX | Label |
|---|---|---|---|
| `grep.match_bg` | `@search_current` | `#0A4C5B` | search current |
| `grep.match_fg` | `@text_match` | `#A4EEFA` | text match |
| `grep.filename` | `cyan` | `#5BCBF8` | Cyan |
| `grep.line_number` | `sapphire` | `#5AA1F6` | Sapphire |
| `grep.separator` | `@text_muted` | `#858AC2` | text muted |

### less / man

| Role | Reference | HEX | Label |
|---|---|---|---|
| `less.bold` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `less.underline` | `mint` | `#57DCAE` | Mint |
| `less.standout_fg` | `@text_match` | `#A4EEFA` | text match |
| `less.standout_bg` | `@search_current` | `#0A4C5B` | search current |

### Selection

| Role | Reference | HEX | Label |
|---|---|---|---|
| `selection.fg` | `@text_intense` | `#D3DDFD` | text intense |
| `selection.bg` | `@selection` | `#392C60` | selection |

### Search

| Role | Reference | HEX | Label |
|---|---|---|---|
| `search.fg` | `@text_intense` | `#D3DDFD` | text intense |
| `search.bg` | `@search` | `#192F4F` | search |
| `search.current_fg` | `@text_match` | `#A4EEFA` | text match |
| `search.current_bg` | `@search_current` | `#0A4C5B` | search current |

### Readline

| Role | Reference | HEX | Label |
|---|---|---|---|
| `readline.completion_prefix` | `cyan.bright` | `#88DBFD` | Cyan Bright |

### fastfetch

| Role | Reference | HEX | Label |
|---|---|---|---|
| `fastfetch.keys` | `sapphire` | `#5AA1F6` | Sapphire |
| `fastfetch.title` | `emerald` | `#41C36A` | Emerald |
| `fastfetch.separator` | `@text_muted` | `#858AC2` | text muted |
| `fastfetch.output` | `@text_primary` | `#BBC7F0` | text primary |

### Konsole

| Role | Reference | HEX | Label |
|---|---|---|---|
| `konsole.foreground` | `@text_primary` | `#BBC7F0` | text primary |
| `konsole.foreground_intense` | `@text_intense` | `#D3DDFD` | text intense |
| `konsole.background` | `@canvas` | `#0E0D1C` | canvas |
| `konsole.background_intense` | `@canvas` | `#0E0D1C` | canvas |
| `konsole.cursor` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `konsole.cursor_text` | `@canvas` | `#0E0D1C` | canvas |

### Editor Syntax (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `code.text` | `@text_primary` | `#BBC7F0` | text primary |
| `code.emphasis` | `@text_intense` | `#D3DDFD` | text intense |
| `code.keyword` | `magenta.normal` | `#ED5C9E` | Magenta |
| `code.self` | `magenta.normal` | `#ED5C9E` | Magenta |
| `code.type` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `code.type_builtin` | `sapphire.normal` | `#5AA1F6` | Sapphire |
| `code.namespace` | `@text_secondary` | `#9CABE1` | text secondary |
| `code.function` | `aqua.bright` | `#56E2DA` | Aqua Bright |
| `code.function_builtin` | `aqua.normal` | `#38C3BC` | Aqua |
| `code.string` | `mint.normal` | `#57DCAE` | Mint |
| `code.string_alt` | `cyan.normal` | `#5BCBF8` | Cyan |
| `code.escape` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `code.number` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `code.constant` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `code.constant_builtin` | `violet.normal` | `#9D84F5` | Violet |
| `code.annotation` | `amethyst.normal` | `#D57EE9` | Amethyst |
| `code.property` | `@text_primary` | `#BBC7F0` | text primary |
| `code.operator` | `@text_secondary` | `#9CABE1` | text secondary |
| `code.punctuation` | `@text_secondary` | `#9CABE1` | text secondary |
| `code.comment` | `@text_muted` | `#858AC2` | text muted |
| `code.heading` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `code.link` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `code.tag` | `magenta.normal` | `#ED5C9E` | Magenta |
| `code.hint` | `@text_muted` | `#858AC2` | text muted |

### Diagnostics & Status

| Role | Reference | HEX | Label |
|---|---|---|---|
| `status.error` | `magenta.bright` | `#F88DB9` | Magenta Bright |
| `status.warning` | `amethyst.bright` | `#E9A2F9` | Amethyst Bright |
| `status.info` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
| `status.success` | `emerald.bright` | `#66DE86` | Emerald Bright |
| `status.hint` | `@text_muted` | `#858AC2` | text muted |

### Workspace Chrome (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `ui.text` | `@text_primary` | `#BBC7F0` | text primary |
| `ui.text_muted` | `@text_secondary` | `#9CABE1` | text secondary |
| `ui.text_subtle` | `@text_muted` | `#858AC2` | text muted |
| `ui.text_disabled` | `@text_disabled` | `#575782` | text disabled |
| `ui.accent` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `ui.focus` | `violet.normal` | `#9D84F5` | Violet |
| `ui.cursor` | `cyan.bright` | `#88DBFD` | Cyan Bright |
| `ui.canvas` | `@canvas` | `#0E0D1C` | canvas |
| `ui.chrome` | `@surface_dim` | `#141326` | surface dim |
| `ui.elevated` | `@surface` | `#1C1A31` | surface |
| `ui.hover` | `@surface_hover` | `#24213F` | surface hover |
| `ui.selected` | `@selection` | `#392C60` | selection |

### jq

| Role | Reference | HEX | Label |
|---|---|---|---|
| `jq.null` | `@text_muted` | `#858AC2` | text muted |
| `jq.boolean` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `jq.number` | `violet.bright` | `#B9AAF8` | Violet Bright |
| `jq.string` | `mint` | `#57DCAE` | Mint |
| `jq.punctuation` | `@text_secondary` | `#9CABE1` | text secondary |
| `jq.key` | `sapphire.bright` | `#8FBEF8` | Sapphire Bright |
