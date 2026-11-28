# Facet Dusk — Palette Reference

Generated from `palette/facet-dusk.json`. Contrasts are WCAG 2.1 ratios against `#070510`.

## Chromatic Families

| Family | Normal | Contrast | Bright | Contrast | Faint | Contrast |
|---|---|---|---|---|---|---|
| Crimson | `#EE365D` | 5.13:1 | `#FC637E` | 6.96:1 | `#C02C4E` | 3.57:1 |
| Copper | `#E06B22` | 6.06:1 | `#F88940` | 8.33:1 | `#B5571E` | 4.19:1 |
| Emerald | `#15AC67` | 6.87:1 | `#28CA80` | 9.49:1 | `#128B56` | 4.67:1 |
| Turquoise | `#13A9B2` | 7.08:1 | `#24C8D2` | 9.89:1 | `#118892` | 4.78:1 |
| Sapphire | `#2287EE` | 5.56:1 | `#4CA2FA` | 7.57:1 | `#1D6DC2` | 3.87:1 |
| Amethyst | `#AA5AF4` | 5.28:1 | `#C082FC` | 7.55:1 | `#8949C6` | 3.69:1 |

## Foundation Tokens

| Token | HEX | Contrast | Purpose |
|---|---|---|---|
| `canvas` | `#070510` | 1.00:1 | Deep obsidian midnight-violet terminal and editor background |
| `surface_dim` | `#0E091D` | 1.04:1 | Chrome, tmux status bar, secondary panels, dock/bar surfaces |
| `surface` | `#150E2A` | 1.09:1 | Elevated overlay surface, active line highlight, active tmux window |
| `surface_hover` | `#1F153C` | 1.19:1 | Hover state on buttons, rows, and list items |
| `selection` | `#2B1A50` | 1.32:1 | Deep imperial amethyst text and item selection background |
| `search` | `#11294F` | 1.40:1 | Deep cobalt-sapphire secondary search match background |
| `search_current` | `#3E1F0E` | 1.36:1 | Forged copper-mahogany active search match and grep/less match band |
| `border_subtle` | `#1D1436` | 1.16:1 | Indent guides, wrap guides, quiet chromatic indigo hairlines |
| `border` | `#2B1E4E` | 1.35:1 | Pane and panel structural violet-indigo dividers |
| `frame` | `#683B9E` | 2.61:1 | Structural amethyst for prompt frame, tree connectors, and inactive borders |
| `gutter` | `#867ABB` | 5.31:1 | Twilight indigo editor/bat line numbers and gutter grid |
| `text_disabled` | `#4C4585` | 2.41:1 | Muted midnight indigo disabled controls and invisible whitespace markers |
| `text_muted` | `#7D72C8` | 4.92:1 | Dusk-iris comments, prompt separators, hints, ANSI 8 |
| `text_secondary` | `#8A97EE` | 7.46:1 | Cornflower-periwinkle operators, punctuation, Git headers, inactive tmux tabs |
| `text_primary` | `#B2BCFA` | 11.04:1 | Crystalline periwinkle-indigo primary terminal, console, and editor foreground (ANSI 7) |
| `text_intense` | `#D4DCFE` | 14.90:1 | Starlight periwinkle intense/bold foreground, active titles, selection/search foreground (ANSI 15) |

## ANSI 16 Slots

| ANSI | Slot | Reference | HEX | Identity |
|---|---|---|---|---|
| 0 | Black | `@canvas` | `#070510` | canvas |
| 1 | Red | `crimson.normal` | `#EE365D` | Crimson |
| 2 | Green | `emerald.normal` | `#15AC67` | Emerald |
| 3 | Yellow | `copper.normal` | `#E06B22` | Copper |
| 4 | Blue | `sapphire.normal` | `#2287EE` | Sapphire |
| 5 | Magenta | `amethyst.normal` | `#AA5AF4` | Amethyst |
| 6 | Cyan | `turquoise.normal` | `#13A9B2` | Turquoise |
| 7 | White | `@text_primary` | `#B2BCFA` | text primary |
| 8 | Bright Black | `@text_muted` | `#7D72C8` | text muted |
| 9 | Bright Red | `crimson.bright` | `#FC637E` | Crimson Bright |
| 10 | Bright Green | `emerald.bright` | `#28CA80` | Emerald Bright |
| 11 | Bright Yellow | `copper.bright` | `#F88940` | Copper Bright |
| 12 | Bright Blue | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
| 13 | Bright Magenta | `amethyst.bright` | `#C082FC` | Amethyst Bright |
| 14 | Bright Cyan | `turquoise.bright` | `#24C8D2` | Turquoise Bright |
| 15 | Bright White | `@text_intense` | `#D4DCFE` | text intense |

## Derived Surface Tints

| Token | HEX | Recipe | Purpose |
|---|---|---|---|
| `diff_add_bg` | `#0A2621` | 20% `emerald.normal` into `canvas` | Added-line diff background band |
| `diff_del_bg` | `#350F1F` | 20% `crimson.normal` into `canvas` | Removed-line diff background band |
| `warning_bg` | `#321914` | 20% `copper.normal` into `canvas` | Modified/warning surface tint |
| `info_bg` | `#0C1F3C` | 20% `sapphire.normal` into `canvas` | Informational, debugger active line, and incoming merge band |
| `renamed_bg` | `#092630` | 20% `turquoise.normal` into `canvas` | Renamed-file surface tint |
| `hint_bg` | `#170E27` | 10% `amethyst.normal` into `canvas` | Inlay-hint and hint-diagnostic surface tint |

## Semantic Roles

### Bash Prompt

| Role | Reference | HEX | Label |
|---|---|---|---|
| `prompt.frame` | `@frame` | `#683B9E` | frame |
| `prompt.user` | `emerald` | `#15AC67` | Emerald |
| `prompt.root` | `crimson` | `#EE365D` | Crimson |
| `prompt.at` | `@text_muted` | `#7D72C8` | text muted |
| `prompt.host` | `turquoise` | `#13A9B2` | Turquoise |
| `prompt.sep` | `@text_muted` | `#7D72C8` | text muted |
| `prompt.dir` | `sapphire` | `#2287EE` | Sapphire |
| `prompt.dir_leaf` | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
| `prompt.dir_sep` | `@text_muted` | `#7D72C8` | text muted |
| `prompt.branch` | `amethyst` | `#AA5AF4` | Amethyst |
| `prompt.ok` | `emerald` | `#15AC67` | Emerald |
| `prompt.fail` | `crimson` | `#EE365D` | Crimson |
| `prompt.duration` | `copper` | `#E06B22` | Copper |
| `prompt.git_added` | `emerald` | `#15AC67` | Emerald |
| `prompt.git_modified` | `copper` | `#E06B22` | Copper |
| `prompt.git_deleted` | `crimson` | `#EE365D` | Crimson |
| `prompt.git_untracked` | `turquoise` | `#13A9B2` | Turquoise |
| `prompt.git_ahead` | `turquoise` | `#13A9B2` | Turquoise |
| `prompt.git_behind` | `crimson` | `#EE365D` | Crimson |
| `prompt.exit_code` | `crimson` | `#EE365D` | Crimson |

### Files & Tree (LS_COLORS)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `files.directory` | `sapphire` | `#2287EE` | Sapphire |
| `files.writable_dir` | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
| `files.executable` | `emerald` | `#15AC67` | Emerald |
| `files.config` | `copper` | `#E06B22` | Copper |
| `files.archive` | `crimson` | `#EE365D` | Crimson |
| `files.media` | `amethyst` | `#AA5AF4` | Amethyst |
| `files.symlink` | `turquoise` | `#13A9B2` | Turquoise |
| `files.broken` | `crimson` | `#EE365D` | Crimson |
| `files.regular` | `@text_primary` | `#B2BCFA` | text primary |
| `files.log` | `sapphire` | `#2287EE` | Sapphire |
| `files.connector` | `@frame` | `#683B9E` | frame |
| `files.special` | `copper.bright` | `#F88940` | Copper Bright |
| `files.alert_bg` | `~diff_del_bg` | `#350F1F` | diff del bg |
| `files.alert_fg` | `crimson.bright` | `#FC637E` | Crimson Bright |

### bat Syntax

| Role | Reference | HEX | Label |
|---|---|---|---|
| `syntax.keyword` | `crimson` | `#EE365D` | Crimson |
| `syntax.function` | `turquoise` | `#13A9B2` | Turquoise |
| `syntax.class` | `sapphire` | `#2287EE` | Sapphire |
| `syntax.string` | `emerald` | `#15AC67` | Emerald |
| `syntax.number` | `amethyst` | `#AA5AF4` | Amethyst |
| `syntax.constant` | `amethyst` | `#AA5AF4` | Amethyst |
| `syntax.decorator` | `copper` | `#E06B22` | Copper |
| `syntax.punctuation` | `@text_secondary` | `#8A97EE` | text secondary |
| `syntax.text` | `@text_primary` | `#B2BCFA` | text primary |
| `syntax.comment` | `@text_muted` | `#7D72C8` | text muted |
| `syntax.invalid` | `crimson.bright` | `#FC637E` | Crimson Bright |
| `syntax.heading` | `sapphire` | `#2287EE` | Sapphire |
| `syntax.link` | `turquoise` | `#13A9B2` | Turquoise |
| `syntax.raw` | `emerald` | `#15AC67` | Emerald |
| `syntax.line_highlight` | `@surface` | `#150E2A` | surface |
| `syntax.gutter` | `@gutter` | `#867ABB` | gutter |
| `syntax.selection` | `@selection` | `#2B1A50` | selection |

### Git

| Role | Reference | HEX | Label |
|---|---|---|---|
| `git.diff_meta` | `sapphire` | `#2287EE` | Sapphire |
| `git.diff_frag` | `amethyst` | `#AA5AF4` | Amethyst |
| `git.diff_func` | `turquoise` | `#13A9B2` | Turquoise |
| `git.diff_commit` | `amethyst` | `#AA5AF4` | Amethyst |
| `git.old_fg` | `crimson.bright` | `#FC637E` | Crimson Bright |
| `git.old_bg` | `~diff_del_bg` | `#350F1F` | diff del bg |
| `git.new_fg` | `emerald.bright` | `#28CA80` | Emerald Bright |
| `git.new_bg` | `~diff_add_bg` | `#0A2621` | diff add bg |
| `git.added` | `emerald` | `#15AC67` | Emerald |
| `git.deleted` | `crimson` | `#EE365D` | Crimson |
| `git.modified` | `copper` | `#E06B22` | Copper |
| `git.untracked` | `turquoise` | `#13A9B2` | Turquoise |
| `git.branch` | `amethyst` | `#AA5AF4` | Amethyst |
| `git.branch_current` | `amethyst.bright` | `#C082FC` | Amethyst Bright |
| `git.branch_remote` | `sapphire` | `#2287EE` | Sapphire |
| `git.path` | `turquoise` | `#13A9B2` | Turquoise |
| `git.header` | `@text_secondary` | `#8A97EE` | text secondary |
| `git.error` | `crimson` | `#EE365D` | Crimson |
| `git.warning` | `copper.bright` | `#F88940` | Copper Bright |
| `git.hint` | `@text_muted` | `#7D72C8` | text muted |
| `git.tag` | `copper` | `#E06B22` | Copper |
| `git.head` | `turquoise.bright` | `#24C8D2` | Turquoise Bright |

### tmux

| Role | Reference | HEX | Label |
|---|---|---|---|
| `tmux.status_bg` | `@surface_dim` | `#0E091D` | surface dim |
| `tmux.status_fg` | `@text_primary` | `#B2BCFA` | text primary |
| `tmux.window_inactive_fg` | `@text_secondary` | `#8A97EE` | text secondary |
| `tmux.window_active_fg` | `turquoise.bright` | `#24C8D2` | Turquoise Bright |
| `tmux.window_active_bg` | `@surface` | `#150E2A` | surface |
| `tmux.window_activity_fg` | `copper.bright` | `#F88940` | Copper Bright |
| `tmux.window_bell_fg` | `crimson.bright` | `#FC637E` | Crimson Bright |
| `tmux.border` | `@frame` | `#683B9E` | frame |
| `tmux.border_active` | `amethyst.bright` | `#C082FC` | Amethyst Bright |
| `tmux.message_fg` | `turquoise.bright` | `#24C8D2` | Turquoise Bright |
| `tmux.message_bg` | `@surface` | `#150E2A` | surface |
| `tmux.session_dot` | `emerald.bright` | `#28CA80` | Emerald Bright |
| `tmux.clock` | `emerald.bright` | `#28CA80` | Emerald Bright |
| `tmux.right_time` | `@text_secondary` | `#8A97EE` | text secondary |
| `tmux.right_host` | `turquoise.bright` | `#24C8D2` | Turquoise Bright |

### grep & ripgrep

| Role | Reference | HEX | Label |
|---|---|---|---|
| `grep.match_bg` | `@search_current` | `#3E1F0E` | search current |
| `grep.match_fg` | `@text_intense` | `#D4DCFE` | text intense |
| `grep.filename` | `turquoise` | `#13A9B2` | Turquoise |
| `grep.line_number` | `sapphire` | `#2287EE` | Sapphire |
| `grep.separator` | `@text_muted` | `#7D72C8` | text muted |

### less / man

| Role | Reference | HEX | Label |
|---|---|---|---|
| `less.bold` | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
| `less.underline` | `emerald` | `#15AC67` | Emerald |
| `less.standout_fg` | `@text_intense` | `#D4DCFE` | text intense |
| `less.standout_bg` | `@search_current` | `#3E1F0E` | search current |

### Selection

| Role | Reference | HEX | Label |
|---|---|---|---|
| `selection.fg` | `@text_intense` | `#D4DCFE` | text intense |
| `selection.bg` | `@selection` | `#2B1A50` | selection |

### Search

| Role | Reference | HEX | Label |
|---|---|---|---|
| `search.fg` | `@text_intense` | `#D4DCFE` | text intense |
| `search.bg` | `@search` | `#11294F` | search |
| `search.current_bg` | `@search_current` | `#3E1F0E` | search current |

### Readline

| Role | Reference | HEX | Label |
|---|---|---|---|
| `readline.completion_prefix` | `copper.bright` | `#F88940` | Copper Bright |

### fastfetch

| Role | Reference | HEX | Label |
|---|---|---|---|
| `fastfetch.keys` | `sapphire` | `#2287EE` | Sapphire |
| `fastfetch.title` | `emerald` | `#15AC67` | Emerald |
| `fastfetch.separator` | `@text_muted` | `#7D72C8` | text muted |
| `fastfetch.output` | `@text_primary` | `#B2BCFA` | text primary |

### Konsole

| Role | Reference | HEX | Label |
|---|---|---|---|
| `konsole.foreground` | `@text_primary` | `#B2BCFA` | text primary |
| `konsole.foreground_intense` | `@text_intense` | `#D4DCFE` | text intense |
| `konsole.background` | `@canvas` | `#070510` | canvas |
| `konsole.background_intense` | `@canvas` | `#070510` | canvas |
| `konsole.cursor` | `copper.bright` | `#F88940` | Copper Bright |
| `konsole.cursor_text` | `@canvas` | `#070510` | canvas |

### Editor Syntax (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `code.text` | `@text_primary` | `#B2BCFA` | text primary |
| `code.emphasis` | `@text_intense` | `#D4DCFE` | text intense |
| `code.keyword` | `crimson.normal` | `#EE365D` | Crimson |
| `code.self` | `crimson.normal` | `#EE365D` | Crimson |
| `code.type` | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
| `code.type_builtin` | `sapphire.normal` | `#2287EE` | Sapphire |
| `code.namespace` | `@text_secondary` | `#8A97EE` | text secondary |
| `code.function` | `turquoise.bright` | `#24C8D2` | Turquoise Bright |
| `code.function_builtin` | `turquoise.normal` | `#13A9B2` | Turquoise |
| `code.string` | `emerald.bright` | `#28CA80` | Emerald Bright |
| `code.string_alt` | `emerald.normal` | `#15AC67` | Emerald |
| `code.escape` | `copper.bright` | `#F88940` | Copper Bright |
| `code.number` | `amethyst.bright` | `#C082FC` | Amethyst Bright |
| `code.constant` | `amethyst.bright` | `#C082FC` | Amethyst Bright |
| `code.constant_builtin` | `amethyst.normal` | `#AA5AF4` | Amethyst |
| `code.annotation` | `copper.normal` | `#E06B22` | Copper |
| `code.property` | `@text_intense` | `#D4DCFE` | text intense |
| `code.operator` | `@text_secondary` | `#8A97EE` | text secondary |
| `code.punctuation` | `@text_secondary` | `#8A97EE` | text secondary |
| `code.comment` | `@text_muted` | `#7D72C8` | text muted |
| `code.heading` | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
| `code.link` | `turquoise.bright` | `#24C8D2` | Turquoise Bright |
| `code.tag` | `crimson.normal` | `#EE365D` | Crimson |
| `code.hint` | `@text_muted` | `#7D72C8` | text muted |

### Diagnostics & Status

| Role | Reference | HEX | Label |
|---|---|---|---|
| `status.error` | `crimson.bright` | `#FC637E` | Crimson Bright |
| `status.warning` | `copper.bright` | `#F88940` | Copper Bright |
| `status.info` | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
| `status.success` | `emerald.bright` | `#28CA80` | Emerald Bright |
| `status.hint` | `@text_muted` | `#7D72C8` | text muted |

### Workspace Chrome (Zed)

| Role | Reference | HEX | Label |
|---|---|---|---|
| `ui.text` | `@text_primary` | `#B2BCFA` | text primary |
| `ui.text_muted` | `@text_secondary` | `#8A97EE` | text secondary |
| `ui.text_subtle` | `@text_muted` | `#7D72C8` | text muted |
| `ui.text_disabled` | `@text_disabled` | `#4C4585` | text disabled |
| `ui.accent` | `amethyst.bright` | `#C082FC` | Amethyst Bright |
| `ui.focus` | `amethyst.normal` | `#AA5AF4` | Amethyst |
| `ui.cursor` | `copper.bright` | `#F88940` | Copper Bright |
| `ui.canvas` | `@canvas` | `#070510` | canvas |
| `ui.chrome` | `@surface_dim` | `#0E091D` | surface dim |
| `ui.elevated` | `@surface` | `#150E2A` | surface |
| `ui.hover` | `@surface_hover` | `#1F153C` | surface hover |
| `ui.selected` | `@selection` | `#2B1A50` | selection |

### jq

| Role | Reference | HEX | Label |
|---|---|---|---|
| `jq.null` | `@text_muted` | `#7D72C8` | text muted |
| `jq.boolean` | `amethyst` | `#AA5AF4` | Amethyst |
| `jq.number` | `amethyst` | `#AA5AF4` | Amethyst |
| `jq.string` | `emerald` | `#15AC67` | Emerald |
| `jq.punctuation` | `@text_primary` | `#B2BCFA` | text primary |
| `jq.key` | `sapphire.bright` | `#4CA2FA` | Sapphire Bright |
