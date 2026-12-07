"""Zed v0.2.0 theme builder derived exclusively from the Palette SSOT."""

from __future__ import annotations

from typing import Any

from facet_dusk.palette import Palette

ANSI_KEYS = ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white")
FAMILY_ORDER = ("sapphire", "amethyst", "aqua", "magenta", "emerald", "violet", "cyan", "mint")

UI_REFS: dict[str, str | None] = {
    "background": "=ui.chrome",
    "surface.background": "=ui.chrome",
    "elevated_surface.background": "=ui.elevated",
    "title_bar.background": "=ui.chrome",
    "title_bar.inactive_background": "=ui.canvas",
    "status_bar.background": "=ui.chrome",
    "toolbar.background": "=ui.canvas",
    "tab_bar.background": "=ui.chrome",
    "tab.inactive_background": "=ui.chrome",
    "tab.active_background": "=ui.canvas",
    "panel.background": "=ui.chrome",
    "panel.overlay_background": "=ui.elevated",
    "panel.overlay_hover": "=ui.hover",
    "panel.focused_border": "@frame",
    "panel.indent_guide": "@border_subtle",
    "panel.indent_guide_active": "@frame/99",
    "panel.indent_guide_hover": "=ui.focus",
    "pane.focused_border": "@frame",
    "pane_group.border": "@border",
    "border": "@border",
    "border.variant": "@border_subtle",
    "border.focused": "=ui.focus/CC",
    "border.selected": "@frame",
    "border.transparent": None,
    "border.disabled": "@border_subtle",
    "element.background": "=ui.elevated",
    "element.hover": "=ui.hover",
    "element.active": "=ui.selected",
    "element.selected": "=ui.selected",
    "element.selection_background": "violet.normal/35",
    "element.disabled": "=ui.chrome",
    "drop_target.background": "violet.normal/24",
    "drop_target.border": "=ui.focus",
    "ghost_element.background": None,
    "ghost_element.hover": "=ui.hover",
    "ghost_element.active": "=ui.selected",
    "ghost_element.selected": "=ui.selected",
    "ghost_element.disabled": None,
    "text": "=ui.text",
    "text.muted": "=ui.text_muted",
    "text.placeholder": "=ui.text_subtle",
    "text.disabled": "=ui.text_disabled",
    "text.accent": "=ui.accent",
    "icon": "=ui.text_muted",
    "icon.muted": "=ui.text_subtle",
    "icon.disabled": "=ui.text_disabled",
    "icon.placeholder": "=ui.text_subtle",
    "icon.accent": "=ui.accent",
    "link_text.hover": "=code.link",
    "search.match_background": "=search.bg/E6",
    "search.active_match_background": "=search.current_bg/F2",
    "scrollbar.thumb.background": "violet.normal/1F",
    "scrollbar.thumb.hover_background": "violet.normal/40",
    "scrollbar.thumb.active_background": "violet.normal/66",
    "scrollbar.thumb.border": None,
    "scrollbar.track.background": None,
    "scrollbar.track.border": "@border_subtle/80",
    "minimap.thumb.background": "violet.normal/1F",
    "minimap.thumb.hover_background": "violet.normal/40",
    "minimap.thumb.active_background": "violet.normal/66",
    "minimap.thumb.border": None,
    "editor.foreground": "=code.text",
    "editor.background": "=ui.canvas",
    "editor.gutter.background": "=ui.canvas",
    "editor.subheader.background": "=ui.chrome",
    "editor.active_line.background": "@surface/B3",
    "editor.highlighted_line.background": "=ui.selected/B3",
    "editor.debugger_active_line.background": "~info_bg",
    "editor.line_number": "@gutter",
    "editor.active_line_number": "=code.text",
    "editor.hover_line_number": "@text_secondary",
    "editor.invisible": "@text_disabled",
    "editor.wrap_guide": "@border_subtle",
    "editor.active_wrap_guide": "@border",
    "editor.indent_guide": "@border_subtle",
    "editor.indent_guide_active": "@frame/B3",
    "editor.document_highlight.read_background": "sapphire.normal/26",
    "editor.document_highlight.write_background": "amethyst.normal/26",
    "editor.document_highlight.bracket_background": "violet.normal/40",
    "editor.code_lens.foreground": "@text_muted",
    "editor.diff_hunk.added.background": "~diff_add_bg/D9",
    "editor.diff_hunk.added.hollow_background": "~diff_add_bg/59",
    "editor.diff_hunk.added.hollow_border": "emerald.normal/73",
    "editor.diff_hunk.deleted.background": "~diff_del_bg/D9",
    "editor.diff_hunk.deleted.hollow_background": "~diff_del_bg/59",
    "editor.diff_hunk.deleted.hollow_border": "magenta.normal/73",
    "version_control.added": "=git.added",
    "version_control.deleted": "=git.deleted",
    "version_control.modified": "=git.modified",
    "version_control.renamed": "=git.untracked",
    "version_control.conflict": "magenta.bright",
    "version_control.ignored": "@text_muted",
    "version_control.word_added": "emerald.normal/59",
    "version_control.word_deleted": "magenta.normal/59",
    "version_control.conflict_marker.ours": "~diff_add_bg",
    "version_control.conflict_marker.theirs": "~info_bg",
    "debugger.accent": "magenta.normal",
}

STATUS_REFS: dict[str, tuple[str, str, str]] = {
    "error": ("=status.error", "~diff_del_bg", "magenta.normal/73"),
    "warning": ("=status.warning", "~warning_bg", "amethyst.normal/73"),
    "info": ("=status.info", "~info_bg", "sapphire.normal/73"),
    "success": ("=status.success", "~diff_add_bg", "emerald.normal/73"),
    "hint": ("=status.hint", "~hint_bg", "@frame"),
    "created": ("=git.added", "~diff_add_bg", "emerald.normal/73"),
    "deleted": ("=git.deleted", "~diff_del_bg", "magenta.normal/73"),
    "modified": ("=git.modified", "~warning_bg", "amethyst.normal/73"),
    "renamed": ("=git.untracked", "~renamed_bg", "cyan.normal/73"),
    "conflict": ("magenta.bright", "~diff_del_bg", "magenta.bright/73"),
    "unreachable": ("@text_muted", "=ui.chrome", "@border"),
    "ignored": ("@text_muted", "=ui.chrome", "@border"),
    "hidden": ("@text_muted", "=ui.chrome", "@border"),
    "predictive": ("@text_muted", "=ui.elevated", "@border"),
}

VIM_REFS: dict[str, str] = {
    "normal": "violet.normal",
    "helix_normal": "violet.normal",
    "insert": "emerald.normal",
    "replace": "magenta.normal",
    "visual": "sapphire.normal",
    "helix_select": "sapphire.normal",
    "visual_line": "cyan.normal",
    "visual_block": "amethyst.normal",
}

I, B = "italic", 700
SYNTAX_REFS: dict[str, str | tuple[str, str | None] | tuple[str, str | None, int | None]] = {
    "primary": "=code.text",
    "variable": "=code.text",
    "variable.parameter": ("=code.text", I),
    "variable.member": "=code.property",
    "variable.builtin": ("=code.self", I),
    "variable.special": ("=code.self", I),
    "property": "=code.property",
    "property.json_key": "=code.type",
    "keyword": "=code.keyword",
    "keyword.modifier": "=code.keyword",
    "type": "=code.type",
    "type.builtin": "=code.type_builtin",
    "type.class": "=code.type",
    "type.interface": ("=code.type", I),
    "interface": ("=code.type", I),
    "type.parameter": ("=code.type_builtin", I),
    "type.enum.member": "=code.constant",
    "type.qualifier": "=code.keyword",
    "enum": "=code.type",
    "constructor": "=code.type",
    "namespace": "=code.namespace",
    "module": "=code.namespace",
    "function": "=code.function",
    "function.method": "=code.function",
    "function.builtin": "=code.function_builtin",
    "function.macro": "=code.annotation",
    "function.decorator": "=code.annotation",
    "function.annotation": "=code.annotation",
    "attribute": "=code.annotation",
    "preproc": "=code.annotation",
    "label": "=code.annotation",
    "string": "=code.string",
    "string.doc": ("=code.comment", I),
    "string.escape": "=code.escape",
    "string.regex": "=code.string_alt",
    "string.regexp": "=code.string_alt",
    "string.special": "=code.escape",
    "string.special.symbol": "=code.constant",
    "string.special.path": "=code.function_builtin",
    "string.special.url": ("=code.function_builtin", I),
    "text.literal": "=code.string_alt",
    "number": "=code.number",
    "boolean": "=code.constant_builtin",
    "constant": "=code.constant",
    "constant.builtin": "=code.constant_builtin",
    "constant.macro": "=code.annotation",
    "variant": "=code.constant",
    "operator": "=code.operator",
    "punctuation": "=code.punctuation",
    "punctuation.bracket": "=code.punctuation",
    "punctuation.delimiter": "=code.punctuation",
    "punctuation.special": "=code.escape",
    "punctuation.list_marker": "=code.annotation",
    "punctuation.markup": "=code.comment",
    "comment": ("=code.comment", I),
    "comment.doc": ("=code.comment", I),
    "comment.documentation": ("=code.comment", I),
    "tag": "=code.tag",
    "tag.component": "=code.type",
    "tag.doctype": "@text_muted",
    "selector": "=code.type",
    "selector.pseudo": "=code.annotation",
    "title": ("=code.heading", None, B),
    "markup.heading": ("=code.heading", None, B),
    "emphasis": ("=code.text", I),
    "emphasis.strong": ("=code.emphasis", None, B),
    "strikethrough": "@text_muted",
    "link_text": "=code.link",
    "link_uri": ("=code.function_builtin", I),
    "markup.link.url": ("=code.function_builtin", I),
    "embedded": "=code.text",
    "diff.plus": "=git.new_fg",
    "diff.minus": "=git.old_fg",
    "diff.delta": "=git.modified",
    "hint": "=code.hint",
    "predictive": ("@text_muted", I),
}


def build_zed_theme(palette: Palette) -> dict[str, Any]:
    """Build the complete Zed v0.2.0 theme object from `palette`."""

    def resolve_ref(ref: str | None) -> str:
        if ref is None:
            return palette.foundation["canvas"] + "00"
        alpha = ""
        if "/" in ref:
            ref, alpha = ref.split("/", 1)
        hex_val = palette.roles[ref[1:]] if ref.startswith("=") else palette.resolve(ref)
        return hex_val + alpha.upper()

    style: dict[str, Any] = {
        "accents": [resolve_ref(f"{fam}.normal") for fam in FAMILY_ORDER],
        "background.appearance": "opaque",
    }
    style.update({k: resolve_ref(v) for k, v in UI_REFS.items()})
    for status_name, (fg, bg, border) in STATUS_REFS.items():
        style[status_name] = resolve_ref(fg)
        style[f"{status_name}.background"] = resolve_ref(bg)
        style[f"{status_name}.border"] = resolve_ref(border)

    for mode, ref in VIM_REFS.items():
        style[f"vim.{mode}.background"] = resolve_ref(ref)
        style[f"vim.{mode}.foreground"] = resolve_ref("@canvas")
    style["vim.yank.background"] = resolve_ref("amethyst.normal/4D")
    style["vim.helix_jump_label.foreground"] = resolve_ref("amethyst.bright")

    canvas = palette.foundation["canvas"]
    fg = palette.foundation["text_primary"]
    fg_bright = palette.foundation["text_intense"]
    style.update({
        "terminal.background": canvas,
        "terminal.ansi.background": canvas,
        "terminal.foreground": fg,
        "terminal.bright_foreground": fg_bright,
        "terminal.dim_foreground": palette.faint(fg),
    })
    for idx, key in enumerate(ANSI_KEYS):
        style[f"terminal.ansi.{key}"] = palette.ansi[idx]
        style[f"terminal.ansi.bright_{key}"] = palette.ansi[idx + 8]
        style[f"terminal.ansi.dim_{key}"] = palette.faint(palette.ansi[idx])

    players: list[dict[str, str]] = [
        {
            "cursor": resolve_ref("=ui.cursor"),
            "background": resolve_ref("=ui.cursor"),
            "selection": resolve_ref("=selection.bg/E6"),
        }
    ]
    for fam in ("cyan", "emerald", "sapphire", "violet", "magenta", "amethyst", "aqua", "mint"):
        players.append({
            "cursor": resolve_ref(f"{fam}.bright"),
            "background": resolve_ref(f"{fam}.bright"),
            "selection": resolve_ref(f"{fam}.normal/30"),
        })
    style["players"] = players

    syntax: dict[str, dict[str, Any]] = {}
    for scope_key, spec in SYNTAX_REFS.items():
        if isinstance(spec, str):
            ref, font_style, font_weight = spec, None, None
        else:
            padded = spec + (None, None)
            ref, font_style, font_weight = padded[0], padded[1], padded[2]
        syntax[scope_key] = {
            "color": resolve_ref(ref),
            "font_style": font_style,
            "font_weight": font_weight,
        }
    style["syntax"] = syntax

    return {
        "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
        "name": palette.name,
        "author": "Facet Dusk",
        "themes": [{"name": palette.name, "appearance": "dark", "style": style}],
    }
