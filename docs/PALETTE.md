# Facet Dusk — Palette Reference

Generated from `palette/facet-dusk.json`. Contrasts are WCAG 2.1 ratios against `#000000`. OKLCH columns list perceived lightness, chroma, and hue in degrees.

## Chromatic Families

| Family | Normal | OKLCH | Contrast | Bright | OKLCH | Contrast | Faint | Contrast |
|---|---|---|---|---|---|---|---|---|
| Magenta | `#F551A3` | 0.682 0.213 353 | 6.59:1 | `#FA75B2` | 0.736 0.174 353 | 8.25:1 | `#C44182` | 4.43:1 |
| Amethyst | `#CE63EC` | 0.682 0.215 318 | 6.62:1 | `#DD7FF8` | 0.743 0.191 318 | 8.47:1 | `#A54FBD` | 4.45:1 |
| Violet | `#A07EFB` | 0.681 0.179 294 | 6.87:1 | `#AE97FA` | 0.736 0.141 293 | 8.61:1 | `#8065C9` | 4.62:1 |
| Sapphire | `#558BFB` | 0.655 0.176 263 | 6.47:1 | `#77A2F5` | 0.716 0.131 263 | 8.27:1 | `#446FC9` | 4.36:1 |
| Cyan | `#28AAEA` | 0.700 0.141 237 | 8.03:1 | `#4DBDFA` | 0.760 0.133 236 | 9.98:1 | `#2088BB` | 5.30:1 |
| Aqua | `#21A3AD` | 0.655 0.105 203 | 6.91:1 | `#1AB8C3` | 0.714 0.118 203 | 8.69:1 | `#1A828A` | 4.60:1 |
| Mint | `#21B98E` | 0.701 0.136 168 | 8.39:1 | `#34CDA0` | 0.760 0.141 168 | 10.39:1 | `#1A9472` | 5.52:1 |
| Emerald | `#16AE43` | 0.656 0.189 147 | 7.17:1 | `#2BC050` | 0.709 0.196 147 | 8.76:1 | `#128B36` | 4.77:1 |

## Foundation Tokens

| Token | HEX | OKLCH | Contrast | Purpose |
|---|---|---|---|---|
| `canvas` | `#000000` | 0.000 0.000 0 | 1.00:1 | Pure-black terminal and editor background |
| `surface_dim` | `#0C0D20` | 0.170 0.039 279 | 1.09:1 | Deep indigo chrome and secondary panels |
| `surface` | `#14152E` | 0.210 0.049 280 | 1.18:1 | Elevated indigo overlays, active line, the active tmux window |
| `surface_hover` | `#1C1E3C` | 0.250 0.056 279 | 1.30:1 | Hover state on rows, buttons, and list items |
| `selection` | `#32215E` | 0.306 0.104 292 | 1.51:1 | Violet text and item selection background |
| `search` | `#0C2048` | 0.254 0.079 262 | 1.32:1 | Sapphire secondary search-match background |
| `search_current` | `#124049` | 0.345 0.051 213 | 1.86:1 | Deep cyan band for the active match in grep, ripgrep, less, and editors |
| `text_match` | `#5FDFF6` | 0.841 0.116 211 | 13.37:1 | Vivid sky-cyan text on the active search band |
| `border_subtle` | `#1A1C37` | 0.240 0.051 279 | 1.27:1 | Indent guides, wrap guides, quiet hairlines |
| `border` | `#292B54` | 0.310 0.073 279 | 1.57:1 | Quiet pane and panel dividers; ANSI 0 so black backgrounds read as a raised panel |
| `frame` | `#7349D3` | 0.529 0.201 292 | 3.62:1 | Structural violet for focus, the active pane border, and UI component outlines |
| `gutter` | `#787EBB` | 0.613 0.092 279 | 5.50:1 | Line numbers in editors and bat |
| `text_disabled` | `#4F5393` | 0.470 0.103 279 | 2.99:1 | Disabled controls and invisible-whitespace markers |
| `text_muted` | `#777DC0` | 0.613 0.101 279 | 5.48:1 | Slate-periwinkle comments, separators, hints (ANSI 8) |
| `text_secondary` | `#939AD7` | 0.704 0.090 279 | 7.84:1 | Periwinkle operators, punctuation, Git headers, inactive tmux windows |
| `text_primary` | `#B0B7ED` | 0.793 0.077 279 | 10.84:1 | Periwinkle body text for terminals, consoles, and editors (ANSI 7): clearly tinted, never silver or white |
| `text_intense` | `#C1C4FA` | 0.836 0.075 282 | 12.54:1 | Bold and selected text, active titles (ANSI 15); the lightest periwinkle, used sparingly and never near-white |

## ANSI 16 Slots

| ANSI | Slot | Reference | HEX | Identity |
|---|---|---|---|---|
| 0 | Black | `@border` | `#292B54` | border |
| 1 | Red | `magenta.normal` | `#F551A3` | Magenta |
| 2 | Green | `emerald.normal` | `#16AE43` | Emerald |
| 3 | Yellow | `amethyst.normal` | `#CE63EC` | Amethyst |
| 4 | Blue | `sapphire.normal` | `#558BFB` | Sapphire |
| 5 | Magenta | `violet.normal` | `#A07EFB` | Violet |
| 6 | Cyan | `cyan.normal` | `#28AAEA` | Cyan |
| 7 | White | `@text_primary` | `#B0B7ED` | text primary |
| 8 | Bright Black | `@text_muted` | `#777DC0` | text muted |
| 9 | Bright Red | `magenta.bright` | `#FA75B2` | Magenta Bright |
| 10 | Bright Green | `emerald.bright` | `#2BC050` | Emerald Bright |
| 11 | Bright Yellow | `amethyst.bright` | `#DD7FF8` | Amethyst Bright |
| 12 | Bright Blue | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| 13 | Bright Magenta | `violet.bright` | `#AE97FA` | Violet Bright |
| 14 | Bright Cyan | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| 15 | Bright White | `@text_intense` | `#C1C4FA` | text intense |

## Derived Surface Tints

| Token | HEX | Recipe | Purpose |
|---|---|---|---|
| `diff_add_bg` | `#04230D` | 20% `emerald.normal` into `canvas` | Added-line diff background band |
| `diff_del_bg` | `#311021` | 20% `magenta.normal` into `canvas` | Removed-line diff background band and setuid alerts |
| `warning_bg` | `#29142F` | 20% `amethyst.normal` into `canvas` | Modified/warning surface tint |
| `info_bg` | `#111C32` | 20% `sapphire.normal` into `canvas` | Informational, debugger active line, and incoming merge band |
| `renamed_bg` | `#08222F` | 20% `cyan.normal` into `canvas` | Renamed-file surface tint |
| `hint_bg` | `#100D19` | 10% `violet.normal` into `canvas` | Inlay-hint and hint-diagnostic surface tint |

## Semantic Roles

### Bash Prompt

| Role | Reference | HEX | Label |
|---|---|---|---|
| `prompt.user` | `emerald` | `#16AE43` | Emerald |
| `prompt.root` | `magenta` | `#F551A3` | Magenta |
| `prompt.at` | `@text_muted` | `#777DC0` | text muted |
| `prompt.host` | `aqua` | `#21A3AD` | Aqua |
| `prompt.sep` | `@text_muted` | `#777DC0` | text muted |
| `prompt.dir` | `sapphire` | `#558BFB` | Sapphire |
| `prompt.dir_leaf` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `prompt.dir_sep` | `@text_muted` | `#777DC0` | text muted |
| `prompt.branch` | `violet` | `#A07EFB` | Violet |
| `prompt.ok` | `violet.bright` | `#AE97FA` | Violet Bright |
| `prompt.duration` | `@text_muted` | `#777DC0` | text muted |
| `prompt.jobs` | `violet` | `#A07EFB` | Violet |
| `prompt.venv` | `mint` | `#21B98E` | Mint |
| `prompt.git_added` | `emerald` | `#16AE43` | Emerald |
| `prompt.git_modified` | `amethyst` | `#CE63EC` | Amethyst |
| `prompt.git_deleted` | `magenta` | `#F551A3` | Magenta |
| `prompt.git_untracked` | `@text_secondary` | `#939AD7` | text secondary |
| `prompt.git_conflict` | `magenta.bright` | `#FA75B2` | Magenta Bright |
| `prompt.git_ahead` | `cyan` | `#28AAEA` | Cyan |
| `prompt.git_behind` | `cyan` | `#28AAEA` | Cyan |
| `prompt.exit_code` | `magenta` | `#F551A3` | Magenta |
| `prompt.repo` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `prompt.git_state` | `amethyst.bright` | `#DD7FF8` | Amethyst Bright |
| `prompt.git_stash` | `@text_muted` | `#777DC0` | text muted |
| `prompt.readonly` | `amethyst` | `#CE63EC` | Amethyst |
| `prompt.label` | `@text_muted` | `#777DC0` | text muted |
| `prompt.connector` | `@frame` | `#7349D3` | frame |
| `prompt.icon` | `cyan` | `#28AAEA` | Cyan |
| `prompt.seg_a` | `@surface_hover` | `#1C1E3C` | surface hover |
| `prompt.seg_a_bg` | `@surface_hover` | `#1C1E3C` | surface hover |
| `prompt.seg_b` | `@surface` | `#14152E` | surface |
| `prompt.seg_b_bg` | `@surface` | `#14152E` | surface |
| `prompt.input` | `cyan` | `#28AAEA` | Cyan |
| `prompt.input_bg` | `cyan` | `#28AAEA` | Cyan |
| `prompt.input_fail` | `magenta` | `#F551A3` | Magenta |
| `prompt.input_fail_bg` | `magenta` | `#F551A3` | Magenta |
| `prompt.input_glyph` | `@canvas` | `#000000` | canvas |

### Files & Tree (LS_COLORS)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `files.directory` | `sapphire` | `#558BFB` | Sapphire |
| `files.writable_dir` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `files.executable` | `emerald` | `#16AE43` | Emerald |
| `files.config` | `amethyst` | `#CE63EC` | Amethyst |
| `files.archive` | `magenta` | `#F551A3` | Magenta |
| `files.media` | `violet` | `#A07EFB` | Violet |
| `files.symlink` | `cyan` | `#28AAEA` | Cyan |
| `files.broken` | `magenta` | `#F551A3` | Magenta |
| `files.regular` | `@text_primary` | `#B0B7ED` | text primary |
| `files.log` | `aqua` | `#21A3AD` | Aqua |
| `files.connector` | `@text_disabled` | `#4F5393` | text disabled |
| `files.special` | `violet.bright` | `#AE97FA` | Violet Bright |
| `files.alert_bg` | `~diff_del_bg` | `#311021` | diff del bg |
| `files.alert_fg` | `magenta.bright` | `#FA75B2` | Magenta Bright |

### bat Syntax

| Role | Reference | HEX | Label |
|---|---|---|---|
| `syntax.keyword` | `magenta` | `#F551A3` | Magenta |
| `syntax.function` | `aqua.bright` | `#1AB8C3` | Aqua Bright |
| `syntax.class` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `syntax.string` | `mint` | `#21B98E` | Mint |
| `syntax.number` | `violet.bright` | `#AE97FA` | Violet Bright |
| `syntax.constant` | `violet.bright` | `#AE97FA` | Violet Bright |
| `syntax.decorator` | `amethyst` | `#CE63EC` | Amethyst |
| `syntax.punctuation` | `@text_secondary` | `#939AD7` | text secondary |
| `syntax.text` | `@text_primary` | `#B0B7ED` | text primary |
| `syntax.comment` | `@text_muted` | `#777DC0` | text muted |
| `syntax.invalid` | `magenta.bright` | `#FA75B2` | Magenta Bright |
| `syntax.heading` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `syntax.link` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `syntax.raw` | `mint` | `#21B98E` | Mint |
| `syntax.escape` | `cyan` | `#28AAEA` | Cyan |
| `syntax.line_highlight` | `@surface` | `#14152E` | surface |
| `syntax.gutter` | `@gutter` | `#787EBB` | gutter |
| `syntax.selection` | `@selection` | `#32215E` | selection |

### Git

| Role | Reference | HEX | Label |
|---|---|---|---|
| `git.diff_meta` | `sapphire` | `#558BFB` | Sapphire |
| `git.diff_frag` | `violet` | `#A07EFB` | Violet |
| `git.diff_func` | `aqua` | `#21A3AD` | Aqua |
| `git.diff_commit` | `amethyst` | `#CE63EC` | Amethyst |
| `git.old_fg` | `magenta.bright` | `#FA75B2` | Magenta Bright |
| `git.old_bg` | `~diff_del_bg` | `#311021` | diff del bg |
| `git.new_fg` | `emerald.bright` | `#2BC050` | Emerald Bright |
| `git.new_bg` | `~diff_add_bg` | `#04230D` | diff add bg |
| `git.added` | `emerald` | `#16AE43` | Emerald |
| `git.deleted` | `magenta` | `#F551A3` | Magenta |
| `git.modified` | `amethyst` | `#CE63EC` | Amethyst |
| `git.untracked` | `cyan` | `#28AAEA` | Cyan |
| `git.branch` | `violet` | `#A07EFB` | Violet |
| `git.branch_current` | `violet.bright` | `#AE97FA` | Violet Bright |
| `git.branch_remote` | `sapphire` | `#558BFB` | Sapphire |
| `git.path` | `cyan` | `#28AAEA` | Cyan |
| `git.header` | `@text_secondary` | `#939AD7` | text secondary |
| `git.error` | `magenta` | `#F551A3` | Magenta |
| `git.warning` | `amethyst.bright` | `#DD7FF8` | Amethyst Bright |
| `git.hint` | `@text_muted` | `#777DC0` | text muted |
| `git.tag` | `amethyst` | `#CE63EC` | Amethyst |
| `git.head` | `cyan.bright` | `#4DBDFA` | Cyan Bright |

### tmux

| Role | Reference | HEX | Label |
|---|---|---|---|
| `tmux.status_bg` | `@canvas` | `#000000` | canvas |
| `tmux.status_fg` | `@text_primary` | `#B0B7ED` | text primary |
| `tmux.window_inactive_fg` | `@text_secondary` | `#939AD7` | text secondary |
| `tmux.window_active_fg` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `tmux.window_active_bg` | `@surface` | `#14152E` | surface |
| `tmux.window_activity_fg` | `amethyst.bright` | `#DD7FF8` | Amethyst Bright |
| `tmux.window_bell_fg` | `magenta.bright` | `#FA75B2` | Magenta Bright |
| `tmux.border` | `@border` | `#292B54` | border |
| `tmux.border_active` | `@text_disabled` | `#4F5393` | text disabled |
| `tmux.message_fg` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `tmux.message_bg` | `@surface` | `#14152E` | surface |
| `tmux.prefix` | `amethyst.bright` | `#DD7FF8` | Amethyst Bright |
| `tmux.mode` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `tmux.clock` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `tmux.right_time` | `@text_secondary` | `#939AD7` | text secondary |
| `tmux.right_host` | `aqua` | `#21A3AD` | Aqua |
| `tmux.window_index` | `@text_muted` | `#777DC0` | text muted |
| `tmux.session` | `violet.bright` | `#AE97FA` | Violet Bright |

### grep & ripgrep

| Role | Reference | HEX | Label |
|---|---|---|---|
| `grep.match_bg` | `@search_current` | `#124049` | search current |
| `grep.match_fg` | `@text_match` | `#5FDFF6` | text match |
| `grep.filename` | `cyan` | `#28AAEA` | Cyan |
| `grep.line_number` | `sapphire` | `#558BFB` | Sapphire |
| `grep.separator` | `@text_muted` | `#777DC0` | text muted |

### less / man

| Role | Reference | HEX | Label |
|---|---|---|---|
| `less.bold` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `less.underline` | `mint` | `#21B98E` | Mint |
| `less.standout_fg` | `@text_match` | `#5FDFF6` | text match |
| `less.standout_bg` | `@search_current` | `#124049` | search current |

### Selection

| Role | Reference | HEX | Label |
|---|---|---|---|
| `selection.fg` | `@text_intense` | `#C1C4FA` | text intense |
| `selection.bg` | `@selection` | `#32215E` | selection |

### Search

| Role | Reference | HEX | Label |
|---|---|---|---|
| `search.fg` | `@text_intense` | `#C1C4FA` | text intense |
| `search.bg` | `@search` | `#0C2048` | search |
| `search.current_fg` | `@text_match` | `#5FDFF6` | text match |
| `search.current_bg` | `@search_current` | `#124049` | search current |

### Readline

| Role | Reference | HEX | Label |
|---|---|---|---|
| `readline.completion_prefix` | `cyan.bright` | `#4DBDFA` | Cyan Bright |

### fastfetch

| Role | Reference | HEX | Label |
|---|---|---|---|
| `fastfetch.keys` | `sapphire` | `#558BFB` | Sapphire |
| `fastfetch.title` | `emerald` | `#16AE43` | Emerald |
| `fastfetch.separator` | `@text_muted` | `#777DC0` | text muted |
| `fastfetch.output` | `@text_primary` | `#B0B7ED` | text primary |

### Konsole

| Role | Reference | HEX | Label |
|---|---|---|---|
| `konsole.foreground` | `@text_primary` | `#B0B7ED` | text primary |
| `konsole.foreground_intense` | `@text_intense` | `#C1C4FA` | text intense |
| `konsole.background` | `@canvas` | `#000000` | canvas |
| `konsole.background_intense` | `@canvas` | `#000000` | canvas |
| `konsole.cursor` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `konsole.cursor_text` | `@canvas` | `#000000` | canvas |

### Editor Syntax (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `code.text` | `@text_primary` | `#B0B7ED` | text primary |
| `code.emphasis` | `@text_intense` | `#C1C4FA` | text intense |
| `code.keyword` | `magenta.normal` | `#F551A3` | Magenta |
| `code.self` | `magenta.normal` | `#F551A3` | Magenta |
| `code.type` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `code.type_builtin` | `sapphire.normal` | `#558BFB` | Sapphire |
| `code.namespace` | `@text_secondary` | `#939AD7` | text secondary |
| `code.function` | `aqua.bright` | `#1AB8C3` | Aqua Bright |
| `code.function_builtin` | `aqua.normal` | `#21A3AD` | Aqua |
| `code.string` | `mint.normal` | `#21B98E` | Mint |
| `code.string_alt` | `cyan.normal` | `#28AAEA` | Cyan |
| `code.escape` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `code.number` | `violet.bright` | `#AE97FA` | Violet Bright |
| `code.constant` | `violet.bright` | `#AE97FA` | Violet Bright |
| `code.constant_builtin` | `violet.normal` | `#A07EFB` | Violet |
| `code.annotation` | `amethyst.normal` | `#CE63EC` | Amethyst |
| `code.property` | `@text_primary` | `#B0B7ED` | text primary |
| `code.operator` | `@text_secondary` | `#939AD7` | text secondary |
| `code.punctuation` | `@text_secondary` | `#939AD7` | text secondary |
| `code.comment` | `@text_muted` | `#777DC0` | text muted |
| `code.heading` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `code.link` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `code.tag` | `magenta.normal` | `#F551A3` | Magenta |
| `code.hint` | `@text_muted` | `#777DC0` | text muted |

### Diagnostics & Status

| Role | Reference | HEX | Label |
|---|---|---|---|
| `status.error` | `magenta.bright` | `#FA75B2` | Magenta Bright |
| `status.warning` | `amethyst.bright` | `#DD7FF8` | Amethyst Bright |
| `status.info` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
| `status.success` | `emerald.bright` | `#2BC050` | Emerald Bright |
| `status.hint` | `@text_muted` | `#777DC0` | text muted |

### Workspace Chrome (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `ui.text` | `@text_primary` | `#B0B7ED` | text primary |
| `ui.text_muted` | `@text_secondary` | `#939AD7` | text secondary |
| `ui.text_subtle` | `@text_muted` | `#777DC0` | text muted |
| `ui.text_disabled` | `@text_disabled` | `#4F5393` | text disabled |
| `ui.accent` | `violet.bright` | `#AE97FA` | Violet Bright |
| `ui.focus` | `violet.normal` | `#A07EFB` | Violet |
| `ui.cursor` | `cyan.bright` | `#4DBDFA` | Cyan Bright |
| `ui.canvas` | `@canvas` | `#000000` | canvas |
| `ui.chrome` | `@surface_dim` | `#0C0D20` | surface dim |
| `ui.elevated` | `@surface` | `#14152E` | surface |
| `ui.hover` | `@surface_hover` | `#1C1E3C` | surface hover |
| `ui.selected` | `@selection` | `#32215E` | selection |

### jq

| Role | Reference | HEX | Label |
|---|---|---|---|
| `jq.null` | `@text_muted` | `#777DC0` | text muted |
| `jq.boolean` | `violet.bright` | `#AE97FA` | Violet Bright |
| `jq.number` | `violet.bright` | `#AE97FA` | Violet Bright |
| `jq.string` | `mint` | `#21B98E` | Mint |
| `jq.punctuation` | `@text_secondary` | `#939AD7` | text secondary |
| `jq.key` | `sapphire.bright` | `#77A2F5` | Sapphire Bright |
