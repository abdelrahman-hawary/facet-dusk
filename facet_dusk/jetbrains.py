"""JetBrains IDE theme plugin: Islands-based UI theme, editor scheme, terminal and console colors.

Every color is resolved from the palette. IntelliJ's Islands Dark theme is built from named
16-step ramps (`gray-10` .. `gray-160`, `blue-*`, ...). The Facet Dusk theme inherits Islands
Dark and redefines those ramps, so every UI surface that references them follows the palette.
"""

from __future__ import annotations

import io
import json
from typing import Any
import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr
import zipfile

from facet_dusk.color import max_srgb_chroma, mix_srgb, oklch_to_hex, srgb_to_oklch
from facet_dusk.palette import Palette

THEME_ID = "FacetDusk"
PLUGIN_ID = "facet-dusk.theme"
PLUGIN_JAR = "facet-dusk-theme.jar"
SCHEME_PATH = "/themes/FacetDusk.xml"
THEME_PATH = "/themes/FacetDusk.theme.json"
PLUGIN_VERSION = "1.0"
SINCE_BUILD = "253"
UPDATE_REPOSITORY = "updatePlugins.xml"
STEPS = tuple(range(10, 170, 10))

# Islands ramp name -> Facet Dusk family, matching the terminal semantics: violet is the
# interface accent, amethyst carries warnings, magenta errors, emerald success. The warm
# orange ramp becomes cyan so it stays distinct from both errors and warnings.
RAMP_FAMILIES = {
    "blue": "violet",       # brand accent, focus, selection
    "purple": "sapphire",   # secondary accents and badges
    "green": "emerald",     # success, run
    "red": "magenta",       # errors, stop
    "yellow": "amethyst",   # warnings
    "orange": "cyan",       # file colors, avatars
    "teal": "aqua",
}
# Share of the family color mixed into the canvas for the dark half of a ramp; step 100 is the
# normal tier and 110 the bright tier. Higher steps lighten the bright tier at its own hue,
# covering this share of the way to text_intense's lightness, so they stay saturated: mixing in
# the periwinkle text tone would turn greens and teals gray.
DARK_WEIGHTS = (0.08, 0.12, 0.17, 0.24, 0.32, 0.42, 0.50, 0.58, 0.78)
LIGHT_WEIGHTS = (0.25, 0.45, 0.65, 0.80, 0.90)
# ExperimentalDark, which Islands Dark extends, names its own steps (Gray1 .. Gray14, Blue1 ..).
# Keys that Islands inherits unchanged resolve through those names, so each name takes the
# Facet Dusk ramp step nearest it in stock lightness, in index order.
EXPERIMENTAL_STEPS = {
    "Gray": (20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 130, 140, 150, 160),
    "Blue": (40, 50, 60, 70, 80, 80, 90, 90, 100, 100, 110, 130, 140),
    "Green": (40, 40, 60, 70, 80, 90, 100, 100, 110, 120, 140, 150),
    "Orange": (40, 60, 70, 80, 90, 100, 100, 110, 120, 130, 140),
    "Purple": (30, 40, 40, 60, 70, 70, 80, 90, 100, 110, 120, 130),
    "Red": (30, 40, 50, 60, 70, 80, 90, 90, 100, 120, 130, 150),
    "Teal": (40, 40, 50, 70, 70, 80, 90, 100, 110, 120, 130, 140),
    "Yellow": (40, 60, 80, 90, 100, 110, 120, 130, 140, 150, 160),
}
# Islands Dark sets these keys to literal stock colors, which bypass the named colors, so the
# window frame, the trial button and similar chrome would stay gray. Each entry names the step
# Islands' own value matches, as `name`, `name/alpha` (hex alpha kept from Islands), or
# `insets,name` for borders.
ISLANDS_LITERALS = {
    "Window.undecorated.border": "1,1,1,1,gray-60",  # one step quieter than Islands: the frame sits on black
    "ComboPopup.border": "1,1,1,1,gray-60",
    **{f"TrialWidget.Default.{k}": v for k, v in (
        ("background", "gray-30"), ("hoverBackground", "gray-40"), ("borderColor", "gray-110"),
        ("hoverBorderColor", "gray-110"), ("foreground", "gray-130"), ("hoverForeground", "gray-130"))},
    **{f"TrialWidget.Progress.{k}": v for k, v in (
        ("background", "gray-30"), ("hoverBackground", "gray-30"), ("borderColor", "gray-80"),
        ("hoverBorderColor", "gray-80"), ("foreground", "gray-90"), ("hoverForeground", "gray-90"))},
    "Badge.disabledBackground": "transparent-white-40",
    "Badge.disabledForeground": "white/66",
    "Badge.graySecondaryBackground": "transparent-white-40",
    "Badge.graySecondaryForeground": "white/CC",
    "DragAndDrop.areaBackground": "transparent-white-10",
    **{f"Ide.Shadow.{side}{n}Color": ("transparent" if n == 0 else "transparent-black-30")
       for side in ("top", "bottom", "left", "right", "topLeft", "topRight", "bottomLeft", "bottomRight") for n in (0, 1)},
    **{f"Notification.Shadow.{side}{n}Color": ("transparent" if n == 0 else "black/10")
       for side in ("top", "bottom", "left", "right", "topLeft", "topRight", "bottomLeft", "bottomRight") for n in (0, 1)},
    "Lesson.shortcutBackground": "gray-60",
    "LineProfiler.IgnoredLine.foreground": "gray-80",
    "LineProfiler.IgnoredLine.labelBackground": "transparent-white-40",
    "LineProfiler.Line.foreground": "gray-100",
    "LineProfiler.Line.hoverBackground": "transparent-white-40",
    "LineProfiler.Line.labelBackground": "transparent-white-20",
    "ManagedIdeBadgeBackground": "gray-40",
    "ManagedIdeBadgeBackgroundHover": "gray-50",
    "ManagedIdeBadgeBorder": "gray-60",
    "ManagedIdeMenuItemHover": "gray-50",
    "NuGet.section.background": "gray-20",
    "NuGet.section.hoverBackground": "gray-30",
    "PresentationAssistant.Pale.Popup.border": "gray-40",
    "PresentationAssistant.Pale.PopupBackground": "gray-40",
    "PresentationAssistant.Pale.keymapLabel": "gray-90",
    "Recap.cardBackground": "gray-20",
    "Recap.cardBorderColor": "gray-20",
    "Recap.cardFooterForeground": "gray-90",
    "Recap.cardHeaderLinkBackground": "gray-30",
    "Recap.cardHeaderSubtitle": "gray-90",
    "Recap.cardHeaderTitle": "gray-150",
    "Recap.chroniclesBackground": "gray-30",
    "Recap.chroniclesBackgroundHovered": "gray-40",
    "Recap.chroniclesBorderColor": "gray-30",
    "Recap.chroniclesForeground": "gray-140",
    "Recap.chroniclesForegroundGreyed": "gray-90",
    "Recap.errorForeground": "gray-140",
    "Recap.ijnext": "purple-60",
    "Review.ChatItem.Hover": "gray-70/33",
    "RunWidget.hoverBackground": "black/19",
    "RunWidget.pressedBackground": "black/28",
    "VersionControl.Log.Commit.Reference.foreground": "gray-80",
    "VersionControl.Log.Commit.hoveredBackground": "white/ED",
    "VersionControl.Log.Commit.unmatchedForeground": "gray-80",
    "VersionControl.MarkerPopup.borderColor": "gray-50",
    "WelcomeScreen.Projects.actions.background": "gray-30",
    # Not set by any bundled theme: IntelliJ falls back to stock red and amber badge dots.
    "IconBadge.errorBackground": "red-100",
    "IconBadge.warningBackground": "yellow-100",
    "IconBadge.successBackground": "green-100",
    "IconBadge.infoBackground": "blue-100",
    "IconBadge.newUiBackground": "blue-100",
}

# IntelliJ project gradients (welcome screen, toolbar tint): name -> family.
GRADIENTS = {
    "g1-amber": "magenta", "g2-rust": "amethyst", "g3-olive": "emerald", "g4-sky": "cyan",
    "g5-cobalt": "sapphire", "g6-plum": "amethyst", "g7-violet": "violet", "g8-ocean": "aqua",
    "g9-grass": "mint",
}
RECENT_PROJECT_FAMILIES = ("magenta", "amethyst", "emerald", "cyan", "sapphire", "violet", "aqua", "mint", "emerald")


def neutral_ramp(palette: Palette) -> dict[int, str]:
    """Map Islands gray steps onto Facet Dusk neutrals, keeping Islands' text-role positions."""
    f = palette.foundation
    mix = mix_srgb
    return {
        10: f["canvas"], 20: f["surface_dim"], 30: f["surface"], 40: f["surface_hover"],
        50: f["border"], 60: f["text_disabled"],
        70: mix(f["text_muted"], f["text_disabled"], 0.5), 80: f["text_muted"],
        90: mix(f["text_secondary"], f["text_muted"], 0.5), 100: f["text_secondary"],
        110: mix(f["text_primary"], f["text_secondary"], 0.4), 120: mix(f["text_primary"], f["text_secondary"], 0.75),
        130: f["text_primary"], 140: mix(f["text_intense"], f["text_primary"], 0.5),
        150: f["text_intense"], 160: f["text_intense"],
    }


def family_ramp(palette: Palette, family: str) -> dict[int, str]:
    tiers = palette.families[family]
    canvas = palette.foundation["canvas"]
    top = srgb_to_oklch(palette.foundation["text_intense"])[0]
    ramp = {step: mix_srgb(tiers["normal"], canvas, w) for step, w in zip(STEPS, DARK_WEIGHTS)}
    ramp[100] = tiers["normal"]
    ramp[110] = tiers["bright"]
    lightness, chroma, hue = srgb_to_oklch(tiers["bright"])
    share = chroma / max_srgb_chroma(lightness, hue)
    for step, w in zip(STEPS[11:], LIGHT_WEIGHTS):
        light = lightness + w * (top - lightness)
        # Keep the bright tier's share of the gamut, never more chroma than the bright tier itself.
        ramp[step] = oklch_to_hex(light, min(chroma, share * max_srgb_chroma(light, hue)), hue)
    return ramp


def _alpha(hex_color: str, alpha: str) -> str:
    return hex_color + alpha


def build_named_colors(palette: Palette) -> dict[str, str]:
    f = palette.foundation
    r = palette.roles
    colors: dict[str, str] = {}
    for step, value in neutral_ramp(palette).items():
        colors[f"gray-{step}"] = value
    for ramp, family in RAMP_FAMILIES.items():
        for step, value in family_ramp(palette, family).items():
            colors[f"{ramp}-{step}"] = value
    # Same alpha steps as Islands, tinted with the palette's own light and dark ends.
    for idx, alpha in enumerate(("10", "17", "21", "29", "3B"), start=1):
        colors[f"transparent-white-{idx}0"] = _alpha(f["text_intense"], alpha)
    for idx, alpha in enumerate(("08", "12", "20", "30", "45"), start=1):
        colors[f"transparent-black-{idx}0"] = _alpha(f["canvas"], alpha)
    for prefix, steps in EXPERIMENTAL_STEPS.items():
        for idx, step in enumerate(steps, start=1):
            colors[f"{prefix}{idx}"] = colors[f"{prefix.lower()}-{step}"]
    colors.update({
        "white": f["text_intense"],
        "black": f["canvas"],
        "transparent": _alpha(f["canvas"], "00"),
        "editor-text": r["code.text"],
        "text-link": r["code.link"],
        "text-over-accent": f["text_intense"],
        "icon-over-accent": f["text_intense"],
        "search-match-bg": f["text_match"],
        "popup-completion-match-text": r["search.current_fg"],
        "selection-bg-active": r["selection.bg"],
        "tab-file-color-mask-bg": _alpha(f["canvas"], "80"),
        "got-it-code-border": _alpha(f["text_intense"], "70"),
        "grad-hor-left": _alpha(f["surface"], "33"),
        "grad-hor-right": _alpha(f["surface"], "4D"),
        "grad-ver-top": _alpha(f["surface"], "1A"),
        "grad-ver-bottom": _alpha(f["surface"], "80"),
    })
    canvas = f["canvas"]
    for name, family in GRADIENTS.items():
        normal = palette.families[family]["normal"]
        colors[f"grad-{name}-a1"] = _alpha(mix_srgb(normal, canvas, 0.45), "FF")
        colors[f"grad-{name}-a2"] = mix_srgb(normal, canvas, 0.20)
        colors[f"grad-{name}-a1-transparent"] = _alpha(mix_srgb(normal, canvas, 0.45), "00")
        colors[f"grad-{name}-a1-secondary"] = mix_srgb(normal, canvas, 0.18)
        colors[f"grad-{name}-bg"] = mix_srgb(normal, canvas, 0.12)
    return colors


def _literal(spec: str, colors: dict[str, str]) -> str:
    """Resolve an ISLANDS_LITERALS entry. Plain names stay references for IntelliJ to resolve."""
    insets, _, ref = spec.rpartition(",")
    name, _, alpha = ref.partition("/")
    if not insets and not alpha:
        return name
    value = colors[name][:7] + alpha if alpha else colors[name]
    return f"{insets},{value}" if insets else value


def build_ui_overrides(palette: Palette) -> dict[str, Any]:
    """Recolor Islands UI keys that carry raw colors instead of ramp references."""
    canvas = palette.foundation["canvas"]
    frame = palette.foundation["frame"]
    fam = palette.families
    tint = lambda family, w: mix_srgb(fam[family]["normal"], canvas, w)
    ui: dict[str, Any] = {
        "Debugger.Variables.valueForeground": "purple-110",
        "Debugger.Variables.changedValueForeground": "blue-110",
        "Debugger.Variables.modifyingValueForeground": "blue-110",
        "Debugger.Variables.collectingDataForeground": "gray-80",
        "Debugger.Variables.evaluatingExpressionForeground": "gray-80",
        "Debugger.Variables.typeForeground": "gray-80",
        "LineProfiler.HotLine.labelBackground": "red-20",
        "LineProfiler.HotLine.foreground": "red-100",
        "LineProfiler.HotLine.hoverBackground": "red-40",
        "Badge.blueSecondaryBackground": "blue-60",
        "Badge.greenSecondaryBackground": "green-60",
        "Badge.purpleSecondaryBackground": "purple-60",
        "MemoryIndicator.usedBackground": "blue-50",
        "DragAndDrop.rowBackground": _alpha(fam["violet"]["normal"], "26"),
        "ToolWindow.Button.DragAndDrop.buttonDropBackground": _alpha(fam["violet"]["normal"], "80"),
        "ToolWindow.DragAndDrop.areaBackground": _alpha(fam["violet"]["normal"], "4D"),
        "ToolWindow.DragAndDrop.hintBackground": _alpha(fam["violet"]["normal"], "1A"),
        "Editor.ToolTip.selectionBackground": "gray-40",
        "List.Tag.background": "gray-40",
        "List.Tag.foreground": "gray-90",
        "MainWindow.Tab.background": "gray-10",
        "MainWindow.FullScreeControl.Background": "gray-50",
        "Review.Branch.Background": "gray-40",
        "Review.Branch.Background.Hover": "gray-50",
        "Review.State.Background": "gray-50",
        "Review.State.Foreground": "gray-90",
        "Slider.buttonColor": "gray-100",
        "Slider.buttonBorderColor": "gray-20",
        "Slider.tickColor": "gray-90",
        "Slider.trackColor": "gray-60",
        "TrialWidget.Alert.foreground": "yellow-100",
        "TrialWidget.Alert.background": "yellow-20",
        "TrialWidget.Alert.borderColor": "yellow-70",
        "TrialWidget.Alert.hoverForeground": "yellow-100",
        "TrialWidget.Alert.hoverBackground": "yellow-40",
        "TrialWidget.Alert.hoverBorderColor": "yellow-70",
        "TrialWidget.Expiring.foreground": "red-100",
        "TrialWidget.Expiring.background": "red-20",
        "TrialWidget.Expiring.borderColor": "red-70",
        "TrialWidget.Expiring.hoverForeground": "red-100",
        "TrialWidget.Expiring.hoverBackground": "red-40",
        "TrialWidget.Expiring.hoverBorderColor": "red-70",
        "TrialWidget.Active.foreground": "green-100",
        "TrialWidget.Active.background": "green-20",
        "TrialWidget.Active.borderColor": "green-70",
        "TrialWidget.Active.hoverForeground": "green-100",
        "TrialWidget.Active.hoverBackground": "green-40",
        "TrialWidget.Active.hoverBorderColor": "green-70",
        "UnattendedHostStatus.warningBackground": "yellow-100",
        "UnattendedHostStatus.warningForeground": "gray-10",
        "UnattendedHostStatus.dangerBackground": "red-100",
        "VersionControl.GitLog.headIconColor": "teal-110",
        "VersionControl.GitLog.localBranchIconColor": "green-100",
        "VersionControl.GitLog.remoteBranchIconColor": "blue-100",
        "VersionControl.GitLog.otherIconColor": "gray-90",
        "VersionControl.GitLog.tagIconColor": "purple-100",
        "VersionControl.Log.Commit.currentBranchBackground": "blue-20",
        "VersionControl.FileHistory.Commit.selectedBranchBackground": "blue-20",
        "VersionControl.Merge.Status.NoConflicts.foreground": "green-100",
        "Recap.errorBackground": "yellow-20",
        "Recap.errorBorder": "yellow-50",
        "HelpBrowser.titleHighlightForeground": "blue-100",
        "DataSummary.Chart.barColor": "blue-100",
        "FileColor.Yellow": tint("amethyst", 0.16),
        "FileColor.Green": tint("emerald", 0.16),
        "FileColor.Orange": tint("magenta", 0.16),
        "FileColor.Rose": tint("magenta", 0.24),
        "FileColor.Violet": tint("violet", 0.20),
        "FileColor.Blue": tint("sapphire", 0.18),
        "FileColor.Gray": "gray-40",
        "ScrollBar": {
            "thumbColor": _alpha(frame, "59"), "hoverThumbColor": _alpha(frame, "99"),
            "thumbBorderColor": _alpha(canvas, "00"), "hoverThumbBorderColor": _alpha(canvas, "00"),
            "trackColor": _alpha(canvas, "00"), "hoverTrackColor": _alpha(canvas, "00"),
            "Transparent.thumbColor": _alpha(frame, "59"), "Transparent.hoverThumbColor": _alpha(frame, "99"),
            "Transparent.thumbBorderColor": _alpha(canvas, "00"),
            "Transparent.hoverThumbBorderColor": _alpha(canvas, "00"),
            "Transparent.trackColor": _alpha(canvas, "00"), "Transparent.hoverTrackColor": _alpha(canvas, "00"),
        },
    }
    named = build_named_colors(palette)
    ui.update({key: _literal(spec, named) for key, spec in ISLANDS_LITERALS.items()})
    for idx, family in enumerate(RECENT_PROJECT_FAMILIES, start=1):
        tiers = fam[family]
        ui[f"RecentProject.Color{idx}.MainToolbarGradientStart"] = mix_srgb(tiers["normal"], canvas, 0.35)
        ui[f"RecentProject.Color{idx}.Avatar.Start"] = tiers["normal"]
        ui[f"RecentProject.Color{idx}.Avatar.End"] = tiers["bright"]
    return ui


def build_icon_palette(palette: Palette) -> dict[str, str]:
    """Map IntelliJ's stock dark icon colors (listed in the palette file) onto Facet Dusk.

    A target of `family.tier*0.2` means that color mixed into the canvas at 20%, which keeps
    the dark fills of stock icons as dark tints of the matching family.
    """
    canvas = palette.foundation["canvas"]
    out: dict[str, str] = {}
    for source, spec in palette.jetbrains_icons.items():
        ref, _, weight = spec.partition("*")
        color = palette.resolve(ref)
        out[source] = mix_srgb(color, canvas, float(weight)) if weight else color
    return out


def build_theme_json(palette: Palette) -> dict[str, Any]:
    return {
        "name": palette.name,
        "dark": True,
        "author": palette.name,
        "parentTheme": "Islands Dark",
        "editorScheme": SCHEME_PATH,
        "colors": build_named_colors(palette),
        "ui": build_ui_overrides(palette),
        "icons": {"ColorPalette": build_icon_palette(palette)},
    }


# -------------------------------------------------------------------------- editor scheme

PLAIN, BOLD, ITALIC, BOLD_ITALIC = 0, 1, 2, 3
# EFFECT_TYPE codes from IntelliJ's scheme format.
BOXED, UNDERLINE, WAVE, STRIKE, DOTTED = 0, 1, 2, 3, 5


def terminal_colors(palette: Palette) -> dict[str, str]:
    """Reworked-terminal block colors shared by the editor scheme and in-place `.icls` updates."""
    roles, found = palette.roles, palette.foundation
    block = {
        "DEFAULT_BACKGROUND": found["canvas"],
        "DEFAULT_FOREGROUND": found["text_primary"],
        "BLOCK_BACKGROUND_END": found["canvas"],
        "BLOCK_BACKGROUND_START": found["surface_dim"],
        "ERROR_BLOCK_STROKE_COLOR": roles["git.error"],
        "GENERATE_COMMAND_CARET_COLOR": roles["konsole.cursor"],
        "GENERATE_COMMAND_PLACEHOLDER_FOREGROUND": found["text_muted"],
        "HOVERED_BLOCK_BACKGROUND_END": found["surface_dim"],
        "HOVERED_BLOCK_BACKGROUND_START": found["surface"],
        "INACTIVE_SELECTED_BLOCK_BACKGROUND": found["surface"],
        "INACTIVE_SELECTED_BLOCK_STROKE_COLOR": roles["tmux.border"],
        "PROMPT_SEPARATOR_COLOR": roles["tmux.border"],
        "SELECTED_BLOCK_BACKGROUND": roles["selection.bg"],
        "SELECTED_BLOCK_STROKE_COLOR": roles["tmux.border_active"],
    }
    colors = {f"BLOCK_TERMINAL_{k}": v for k, v in block.items()}
    colors["CONSOLE_BACKGROUND_KEY"] = found["canvas"]
    return colors


def terminal_attributes(palette: Palette) -> dict[str, dict[str, str | int]]:
    """ANSI, console, and log attributes for the IDE terminal and run consoles."""
    roles, found = palette.roles, palette.foundation
    attrs: dict[str, dict[str, str | int]] = {}
    for idx, base in enumerate(("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white")):
        for bright in (False, True):
            color = palette.ansi[idx + 8 * bright]
            key = base.upper() + ("_BRIGHT" if bright else "")
            attrs[f"BLOCK_TERMINAL_{key}"] = {"fg": color, "bg": color}
            console = key
            if base == "black" and bright:
                console = "DARKGRAY"
            elif base == "white":
                console = "WHITE" if bright else "GRAY"
            attrs[f"CONSOLE_{console}_OUTPUT"] = {"fg": color, "bg": color}
    attrs.update({
        "BLOCK_TERMINAL_COMMAND": {"fg": found["text_intense"]},
        "BLOCK_TERMINAL_GENERATE_COMMAND_PROMPT_TEXT": {"fg": roles["tmux.border_active"]},
        "BLOCK_TERMINAL_SEARCH_ENTRY": {"fg": roles["search.fg"], "bg": roles["search.bg"]},
        "BLOCK_TERMINAL_CURRENT_SEARCH_ENTRY": {"fg": roles["search.current_fg"], "bg": roles["search.current_bg"]},
        "CONSOLE_NORMAL_OUTPUT": {"fg": found["text_primary"]},
        "CONSOLE_SYSTEM_OUTPUT": {"fg": found["text_muted"]},
        "CONSOLE_ERROR_OUTPUT": {"fg": roles["syntax.invalid"]},
        "CONSOLE_USER_INPUT": {"fg": roles["prompt.user"]},
        "CONSOLE_OUTPUT": {"bg": found["canvas"]},
        "CONSOLE_RANGE_TO_EXECUTE": {"effect": roles["prompt.ok"]},
        "TERMINAL_COMMAND_TO_RUN_USING_IDE": {"bg": roles["selection.bg"]},
        "TERMINAL_CLASS_NAME_LOG_REFERENCE": {"effect": roles["syntax.link"]},
        "LOG_ERROR_OUTPUT": {"fg": roles["status.error"]},
        "LOG_WARNING_OUTPUT": {"fg": roles["status.warning"]},
        "LOG_INFO_OUTPUT": {"fg": roles["status.success"]},
        "LOG_DEBUG_OUTPUT": {"fg": roles["files.log"]},
        "LOG_VERBOSE_OUTPUT": {"fg": roles["files.log"]},
        "LOG_EXPIRED_ENTRY": {"fg": found["text_muted"]},
    })
    return attrs


def editor_colors(palette: Palette) -> dict[str, str]:
    r, f, d = palette.roles, palette.foundation, palette.derived
    colors = {
        "CARET_COLOR": r["ui.cursor"],
        "CARET_ROW_COLOR": r["syntax.line_highlight"],
        "SELECTION_BACKGROUND": r["selection.bg"],
        "GUTTER_BACKGROUND": f["canvas"],
        "LINE_NUMBERS_COLOR": f["gutter"],
        "LINE_NUMBER_ON_CARET_ROW_COLOR": f["text_primary"],
        "INDENT_GUIDE": f["border_subtle"],
        "VISUAL_INDENT_GUIDE": f["border_subtle"],
        "SELECTED_INDENT_GUIDE": f["frame"],
        "STRING_CONTENT_INDENT_GUIDE": f["border_subtle"],
        "RIGHT_MARGIN_COLOR": f["border_subtle"],
        "WHITESPACES": f["text_disabled"],
        "SOFT_WRAP_SIGN_COLOR": f["text_disabled"],
        "TEARLINE_COLOR": f["border"],
        "SELECTED_TEARLINE_COLOR": f["frame"],
        "METHOD_SEPARATORS_COLOR": f["border"],
        "FOLDED_TEXT_BORDER_COLOR": f["border"],
        "NOTIFICATION_BACKGROUND": f["surface"],
        "DOCUMENTATION_COLOR": f["surface_dim"],
        "LOOKUP_COLOR": f["surface"],
        "ANNOTATIONS_COLOR": f["text_muted"],
        "ANNOTATIONS_LAST_COMMIT_COLOR": f["text_secondary"],
        "ADDED_LINES_COLOR": r["git.added"],
        "MODIFIED_LINES_COLOR": r["git.modified"],
        "DELETED_LINES_COLOR": r["git.deleted"],
        "WHITESPACES_MODIFIED_LINES_COLOR": palette.resolve("amethyst.bright"),
        "IGNORED_ADDED_LINES_BORDER_COLOR": r["git.added"],
        "IGNORED_MODIFIED_LINES_BORDER_COLOR": r["git.modified"],
        "IGNORED_DELETED_LINES_BORDER_COLOR": r["git.deleted"],
        "RECURSIVE_CALL_ATTRIBUTES": d["hint_bg"].hex,
        "Bookmark.iconBackground": palette.resolve("violet.normal"),
        "Bookmark.Mnemonic.iconBackground": f["surface_hover"],
        "Bookmark.Mnemonic.iconForeground": palette.resolve("violet.bright"),
        "Bookmark.Mnemonic.iconBorderColor": palette.resolve("violet.normal"),
        "FILESTATUS_ADDED": r["git.added"],
        "FILESTATUS_COPIED": r["git.added"],
        "FILESTATUS_addedOutside": palette.resolve("emerald.bright"),
        "FILESTATUS_MODIFIED": r["git.modified"],
        "FILESTATUS_modifiedOutside": palette.resolve("amethyst.bright"),
        "FILESTATUS_DELETED": r["git.deleted"],
        "FILESTATUS_RENAMED": r["git.untracked"],
        "FILESTATUS_UNKNOWN": r["git.untracked"],
        "FILESTATUS_SWITCHED": r["git.branch"],
        "FILESTATUS_MERGED": palette.resolve("magenta.bright"),
        "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_CONFLICTS": palette.resolve("magenta.bright"),
        "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_BOTH_CONFLICTS": palette.resolve("magenta.bright"),
        "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_PROPERTY_CONFLICTS": palette.resolve("magenta.bright"),
        "FILESTATUS_changelistConflict": r["git.deleted"],
        "FILESTATUS_IDEA_FILESTATUS_IGNORED": f["text_muted"],
        "FILESTATUS_IDEA_FILESTATUS_DELETED_FROM_FILE_SYSTEM": f["text_muted"],
        "FILESTATUS_HIJACKED": f["text_muted"],
        "FILESTATUS_OBSOLETE": f["text_muted"],
    }
    canvas, frame = f["canvas"], f["frame"]
    for prefix in ("ScrollBar.", "ScrollBar.Transparent.", "ScrollBar.Mac.", "ScrollBar.Mac.Transparent."):
        colors[prefix + "thumbColor"] = frame + "59"
        colors[prefix + "hoverThumbColor"] = frame + "99"
        colors[prefix + "thumbBorderColor"] = canvas + "00"
        colors[prefix + "hoverThumbBorderColor"] = canvas + "00"
        colors[prefix + "trackColor"] = canvas + "00"
        colors[prefix + "hoverTrackColor"] = canvas + "00"
    colors["Scrollbar.Tabs.TransparentThumbColor"] = frame + "59"
    colors.update(terminal_colors(palette))
    return colors


def editor_attributes(palette: Palette) -> dict[str, dict[str, str | int]]:
    r, f, d = palette.roles, palette.foundation, palette.derived
    c = lambda role: r[f"code.{role}"]
    fam = palette.resolve
    A = lambda fg=None, bg=None, effect=None, etype=None, font=None, stripe=None: {
        k: v for k, v in (("fg", fg), ("bg", bg), ("effect", effect), ("etype", etype),
                          ("font", font), ("stripe", stripe)) if v is not None
    }
    comment = A(c("comment"), font=ITALIC)
    punct = A(c("punctuation"))
    error, warning = r["status.error"], r["status.warning"]
    attrs: dict[str, dict[str, str | int]] = {
        "TEXT": A(c("text"), f["canvas"]),
        "DEFAULT_IDENTIFIER": A(c("text")),
        "DEFAULT_KEYWORD": A(c("keyword")),
        "DEFAULT_NUMBER": A(c("number")),
        "DEFAULT_STRING": A(c("string"), font=PLAIN),
        "DEFAULT_VALID_STRING_ESCAPE": A(c("escape")),
        "DEFAULT_INVALID_STRING_ESCAPE": A(c("string"), effect=error, etype=WAVE),
        "DEFAULT_LINE_COMMENT": comment,
        "DEFAULT_BLOCK_COMMENT": comment,
        "DEFAULT_DOC_COMMENT": comment,
        "DEFAULT_DOC_COMMENT_TAG": A(c("annotation"), font=ITALIC),
        "DEFAULT_DOC_COMMENT_TAG_VALUE": A(c("type_builtin"), font=ITALIC),
        "DEFAULT_DOC_MARKUP": A(f["text_secondary"]),
        "DEFAULT_OPERATION_SIGN": A(c("operator")),
        "DEFAULT_BRACES": punct, "DEFAULT_BRACKETS": punct, "DEFAULT_PARENTHS": punct,
        "DEFAULT_COMMA": punct, "DEFAULT_SEMICOLON": punct, "DEFAULT_DOT": punct,
        "DEFAULT_FUNCTION_DECLARATION": A(c("function")),
        "DEFAULT_FUNCTION_CALL": A(c("function")),
        "DEFAULT_INSTANCE_METHOD": A(c("function")),
        "DEFAULT_STATIC_METHOD": A(c("function"), font=ITALIC),
        "DEFAULT_PREDEFINED_SYMBOL": A(c("function_builtin")),
        "DEFAULT_CLASS_NAME": A(c("type")),
        "DEFAULT_CLASS_REFERENCE": A(c("type")),
        "DEFAULT_INTERFACE_NAME": A(c("type"), font=ITALIC),
        "DEFAULT_METADATA": A(c("annotation"), font=PLAIN),
        "DEFAULT_CONSTANT": A(c("constant")),
        "DEFAULT_STATIC_FIELD": A(c("constant"), font=ITALIC),
        "DEFAULT_INSTANCE_FIELD": A(c("property")),
        "DEFAULT_LOCAL_VARIABLE": A(c("text")),
        "DEFAULT_GLOBAL_VARIABLE": A(c("text")),
        "DEFAULT_PARAMETER": A(c("text"), font=ITALIC),
        "DEFAULT_LABEL": A(c("annotation")),
        "DEFAULT_TAG": A(c("tag")),
        "DEFAULT_ATTRIBUTE": A(c("annotation")),
        "DEFAULT_ENTITY": A(c("escape")),
        "ANNOTATION_NAME_ATTRIBUTES": A(c("annotation")),
        "BAD_CHARACTER": A(effect=error, etype=WAVE),
        "ERRORS_ATTRIBUTES": A(effect=error, etype=WAVE, stripe=error),
        "FILESTATUS_ERRORS": A(effect=error, etype=WAVE, stripe=error),
        "WRONG_REFERENCES_ATTRIBUTES": A(error),
        "RUNTIME_ERROR": A(effect=error, etype=DOTTED, stripe=error),
        "WARNING_ATTRIBUTES": A(effect=warning, etype=WAVE, stripe=warning),
        "GENERIC_SERVER_ERROR_OR_WARNING": A(effect=warning, etype=UNDERLINE, stripe=warning),
        "WEAK_WARNING_ATTRIBUTES": A(effect=f["text_muted"], etype=WAVE),
        "INFO_ATTRIBUTES": A(effect=r["status.info"], etype=WAVE, stripe=r["status.info"]),
        "TYPO": A(effect=fam("cyan.normal"), etype=WAVE),
        "TEXT_STYLE_ERROR": A(effect=error, etype=WAVE, stripe=error),
        "TEXT_STYLE_WARNING": A(effect=warning, etype=WAVE, stripe=warning),
        "TEXT_STYLE_SUGGESTION": A(effect=r["status.info"], etype=UNDERLINE),
        "DEPRECATED_ATTRIBUTES": A(effect=f["text_secondary"], etype=STRIKE),
        "MARKED_FOR_REMOVAL_ATTRIBUTES": A(effect=error, etype=STRIKE),
        "NOT_USED_ELEMENT_ATTRIBUTES": A(f["text_muted"], stripe=f["text_muted"]),
        "CUSTOM_KEYWORD1_ATTRIBUTES": A(c("keyword")),
        "CUSTOM_KEYWORD2_ATTRIBUTES": A(c("type")),
        "CUSTOM_KEYWORD3_ATTRIBUTES": A(c("function")),
        "CUSTOM_KEYWORD4_ATTRIBUTES": A(c("constant")),
        "CUSTOM_STRING_ATTRIBUTES": A(c("string")),
        "CUSTOM_NUMBER_ATTRIBUTES": A(c("number")),
        "CUSTOM_LINE_COMMENT_ATTRIBUTES": comment,
        "CUSTOM_MULTI_LINE_COMMENT_ATTRIBUTES": comment,
        "CUSTOM_VALID_STRING_ESCAPE_ATTRIBUTES": A(c("escape")),
        "CUSTOM_INVALID_STRING_ESCAPE_ATTRIBUTES": A(c("string"), effect=error, etype=WAVE),
        "SEARCH_RESULT_ATTRIBUTES": A(bg=r["search.bg"], stripe=fam("sapphire.normal")),
        "TEXT_SEARCH_RESULT_ATTRIBUTES": A(r["search.current_fg"], r["search.current_bg"], stripe=fam("cyan.normal")),
        "WRITE_SEARCH_RESULT_ATTRIBUTES": A(bg=d["warning_bg"].hex, stripe=fam("amethyst.normal")),
        "IDENTIFIER_UNDER_CARET_ATTRIBUTES": A(bg=d["info_bg"].hex, stripe=fam("sapphire.normal")),
        "WRITE_IDENTIFIER_UNDER_CARET_ATTRIBUTES": A(bg=d["warning_bg"].hex, stripe=fam("amethyst.normal")),
        "MATCHED_BRACE_ATTRIBUTES": A(f["text_intense"], r["selection.bg"], font=BOLD),
        "UNMATCHED_BRACE_ATTRIBUTES": A(error, d["diff_del_bg"].hex),
        "HYPERLINK_ATTRIBUTES": A(c("link"), effect=c("link"), etype=UNDERLINE),
        "FOLLOWED_HYPERLINK_ATTRIBUTES": A(fam("violet.bright"), effect=fam("violet.bright"), etype=UNDERLINE),
        "INACTIVE_HYPERLINK_ATTRIBUTES": A(f["text_muted"], effect=f["text_muted"], etype=UNDERLINE),
        "CTRL_CLICKABLE": A(c("link"), effect=c("link"), etype=UNDERLINE),
        "INLINE_PARAMETER_HINT": A(f["text_muted"], f["surface"]),
        "INLINE_PARAMETER_HINT_HIGHLIGHTED": A(f["text_primary"], f["surface_hover"]),
        "INLINE_PARAMETER_HINT_CURRENT": A(f["text_intense"], r["selection.bg"]),
        "INLAY_DEFAULT": A(f["text_muted"], f["surface"]),
        "INLAY_TEXT_WITHOUT_BACKGROUND": A(f["text_muted"]),
        "INLAY_BUTTON_DEFAULT": A(f["text_secondary"], effect=f["border"]),
        "INLAY_BUTTON_FOCUSED": A(f["text_primary"], effect=f["frame"]),
        "INLAY_BUTTON_HOVERED": A(f["text_primary"], effect=f["frame"]),
        "BREAKPOINT_ATTRIBUTES": A(bg=d["diff_del_bg"].hex, stripe=fam("magenta.normal")),
        "EXECUTIONPOINT_ATTRIBUTES": A(bg=d["info_bg"].hex, stripe=fam("sapphire.normal")),
        "DEBUGGER_INLINED_VALUES": A(f["text_muted"], font=ITALIC),
        "DEBUGGER_INLINED_VALUES_MODIFIED": A(fam("amethyst.bright"), font=ITALIC),
        "DEBUGGER_INLINED_VALUES_EXECUTION_LINE": A(f["text_secondary"], font=ITALIC),
        "TODO_DEFAULT_ATTRIBUTES": A(fam("cyan.normal"), font=ITALIC, stripe=fam("cyan.normal")),
        "BOOKMARKS_ATTRIBUTES": A(stripe=fam("violet.normal")),
        "DELETED_TEXT_ATTRIBUTES": A(f["text_muted"], d["diff_del_bg"].hex, effect=error, etype=STRIKE),
        "DIFF_INSERTED": A(bg=d["diff_add_bg"].hex, stripe=r["git.added"]),
        "DIFF_DELETED": A(bg=d["diff_del_bg"].hex, stripe=r["git.deleted"]),
        "DIFF_MODIFIED": A(bg=d["warning_bg"].hex, stripe=r["git.modified"]),
        "DIFF_CONFLICT": A(bg=d["diff_del_bg"].hex, stripe=fam("magenta.bright")),
        "DUPLICATE_FROM_SERVER": A(bg=d["warning_bg"].hex),
        "DO_NOT_SHOW": A(stripe=f["text_muted"]),
        "LINE_FULL_COVERAGE": A(r["git.added"], font=BOLD),
        "LINE_PARTIAL_COVERAGE": A(r["git.modified"], font=BOLD),
        "LINE_NONE_COVERAGE": A(r["git.deleted"], font=BOLD),
        "CSS.IMPORTANT": A(c("keyword"), font=BOLD),
        "HAML_CLASS": A(c("type")), "HAML_ID": A(c("constant")), "HAML_TAG": A(c("tag")), "HAML_COMMENT": comment,
        "HTML_TAG": A(c("tag")), "HTML_TAG_NAME": A(c("tag")), "HTML_ATTRIBUTE_VALUE": A(c("string")),
        "XML_TAG": A(c("tag")), "XML_TAG_NAME": A(c("tag")), "XML_PROLOGUE": A(c("tag")),
        "JSP_DIRECTIVE_NAME": A(c("keyword"), font=BOLD),
        "JSON.PROPERTY_KEY": A(r["jq.key"]),
        "YAML_SCALAR_KEY": A(r["jq.key"]),
        "PROPERTIES.KEY": A(r["jq.key"]),
        "PROPERTIES.INVALID_STRING_ESCAPE": A(c("string"), effect=error, etype=WAVE),
        "REGEXP.BRACES": A(c("escape")), "REGEXP.BRACKETS": A(c("escape")), "REGEXP.PARENTHS": A(c("escape")),
        "REGEXP.CHAR_CLASS": A(c("string_alt"), font=BOLD),
        "REGEXP.ESC_CHARACTER": A(c("escape"), font=BOLD),
        "REGEXP.META": A(c("escape"), font=BOLD),
        "REGEXP.QUOTE_CHARACTER": A(c("escape"), font=BOLD),
        "SASS_COMMENT": comment, "SASS_DIRECTIVE": A(c("keyword")), "SASS_RULE": A(c("tag")),
        "VELOCITY_DIRECTIVE": A(c("keyword"), font=BOLD), "VELOCITY_KEYWORD": A(c("keyword"), font=BOLD),
        "XPATH.FUNCTION": A(c("function")), "XPATH.KEYWORD": A(c("keyword")), "XPATH.XPATH_NAME": A(c("type")),
        "MARKDOWN_CODE_SPAN": A(c("string")),
        "MARKDOWN_LINK_TEXT": A(c("link")),
        "MARKDOWN_LINK_DESTINATION": A(c("function_builtin"), font=ITALIC),
    }
    for level in range(1, 7):
        attrs[f"MARKDOWN_HEADER_LEVEL_{level}"] = A(c("heading"), font=BOLD)
    for idx, family in enumerate(("sapphire", "amethyst", "aqua", "magenta", "emerald")):
        attrs[f"RAINBOW_COLOR{idx}"] = A(fam(f"{family}.bright"))

    # Keys that Darcula and bundled language plugins color explicitly instead of inheriting.
    raised, hover = f["surface"], f["surface_hover"]
    smart = A(bg=d["diff_add_bg"].hex)
    attrs.update({
        "ANNOTATION_ATTRIBUTE_NAME_ATTRIBUTES": A(c("property")),
        "TYPE_PARAMETER_NAME_ATTRIBUTES": A(c("type_builtin")),
        "IMPLICIT_ANONYMOUS_CLASS_PARAMETER_ATTRIBUTES": A(c("property"), effect=c("property"), etype=UNDERLINE),
        "TEMPLATE_VARIABLE_ATTRIBUTES": A(c("constant")),
        "Static method access": A(c("function"), font=ITALIC),
        "Static property reference ID": A(c("constant"), font=ITALIC),
        "Unresolved reference access": A(f["text_muted"], effect=error, etype=DOTTED),
        "List/map to object conversion": A(c("type"), font=BOLD),
        "Scala Type Alias": A(c("type_builtin")), "Scala Type parameter": A(c("type_builtin")),
        "JS.LOCAL_VARIABLE": A(c("text")),
        "JS.GLOBAL_VARIABLE": A(c("constant"), font=BOLD_ITALIC),
        "JS.GLOBAL_FUNCTION": A(c("function")),
        "JS.INSTANCE_MEMBER_FUNCTION": A(c("function")),
        "JS.REGEXP": A(c("escape")),
        "TS.TYPE_PARAMETER": A(c("type_builtin")),
        "TS.TYPE_GUARD": smart,
        "NG.SIGNAL": A(c("function_builtin")),
        "KOTLIN_LABEL": A(c("annotation")),
        "KOTLIN_NAMED_ARGUMENT": A(c("property")),
        "KOTLIN_CONTEXT_ARGUMENT": A(f["text_secondary"]),
        "KOTLIN_TYPE_PARAMETER": A(c("type_builtin")),
        "KOTLIN_PROPERTY_WITH_BACKING_FIELD": A(bg=d["hint_bg"].hex),
        "KOTLIN_SMART_CAST_VALUE": smart, "KOTLIN_SMART_CONSTANT": smart, "KOTLIN_SMART_CAST_RECEIVER": smart,
        "KOTLIN_COROUTINE_DEBUGGER_VALUE": A(fam("magenta.bright")),
        "KOTLIN_RESOLVED_TO_ERROR": A(effect=error, etype=UNDERLINE, stripe=error),
        "IntelliJComposableCallTextAttributes": A(c("function_builtin")),
        "ComposeStateReadScopeHighlightingTextAttributes": A(bg=d["info_bg"].hex),
        "SQL_SYNTHETIC_ENTITY": A(c("function")),
        "SQL_OUTER_QUERY_COLUMN": A(c("property"), effect=c("property"), etype=UNDERLINE),
        "HTTP_REQUEST_PARAMETER_NAME": A(r["jq.key"], font=PLAIN),
        "HTTP_REQUEST_PARAMETER_VALUE": A(c("string"), font=PLAIN),
        "YAML_ANCHOR": A(c("annotation")),
        "HTML_ATTRIBUTE_NAME": A(c("property")), "XML_ATTRIBUTE_NAME": A(c("property")),
        "HTML_ENTITY_REFERENCE": A(c("escape")), "XML_ENTITY_REFERENCE": A(c("escape")),
        "HTML_CUSTOM_TAG_NAME": A(c("type")), "XML_CUSTOM_TAG_NAME": A(c("type")),
        "CSS.COLOR": A(c("number")), "CSS.URL": A(c("link")),
        "LESS_VARIABLE": A(c("property")), "SASS_VARIABLE": A(c("property")), "SASS_ATTRIBUTE": A(c("property")),
        "SASS_CONSTANT": A(c("constant")), "SASS_MIXIN": A(c("function")),
        "VELOCITY_REFERENCE": A(c("property")), "VELOCITY_SCRIPTING_BACKGROUND": A(bg=f["surface_dim"]),
        "XPATH.XPATH_VARIABLE": A(c("property"), font=BOLD),
        "HAML_RUBY_CODE": A(bg=f["surface_dim"]),
        "PROPERTIES.KEY_VALUE_SEPARATOR": punct,
        "REGEXP.REDUNDANT_ESCAPE": A(f["text_muted"], font=BOLD),
        "REGEXP_MATCHED_GROUPS": A(bg=r["search.bg"]),
        "ATTR_INTERNAL_CALL_ID": A(c("function_builtin"), font=BOLD),
        "MERMAID_DIAGRAM_NAME": A(c("type"), font=BOLD_ITALIC),
        "MERMAID_KEYWORD": A(c("keyword"), font=ITALIC),
        "MERMAID_IDENTIFIER": A(c("property")),
        "MERMAID_EDGE": A(c("operator")),
        "MERMAID_NOTE": A(bg=f["surface_dim"]),
        "MERMAID_GENERIC": A(c("type_builtin")), "MERMAID_TITLE": A(c("heading")),
        "MERMAID_FRONTMATTER_DELIMITER": punct,
        "MARKDOWN_HEADER": A(c("heading"), font=BOLD),
        "MARKDOWN_BLOCK_QUOTE": A(bg=f["surface_dim"]),
        "MARKDOWN_BLOCK_QUOTE_MARKER": A(f["frame"]),
        "MARKDOWN_CODE_BLOCK": A(c("text"), f["surface_dim"], font=PLAIN),
        "MARKDOWN_CODE_FENCE": A(c("text"), f["surface_dim"], font=PLAIN),
        "DEFAULT_TEMPLATE_LANGUAGE_COLOR": A(bg=f["surface_dim"]),
        "INJECTED_LANGUAGE_FRAGMENT": A(bg=f["surface_dim"]),
        "FOLDED_TEXT_ATTRIBUTES": A(f["text_secondary"], raised),
        "BREADCRUMBS_DEFAULT": A(f["text_muted"]),
        "BREADCRUMBS_INACTIVE": A(f["text_disabled"]),
        "BREADCRUMBS_HOVERED": A(f["text_primary"], hover),
        "BREADCRUMBS_CURRENT": A(f["text_intense"], raised),
        "DOC_TIPS_SHORTCUT": A(f["text_secondary"], effect=f["border"], etype=BOXED),
        "INLAY_BUTTON_HINT": A(f["text_muted"]),
        "INLINE_SUGGESTION": A(f["text_muted"], font=ITALIC),
        "INLINE_PROMPT": A(fam("violet.bright")),
        "INLINE_PROMPT_PROGRESS_DARK": A(fam("violet.normal")),
        "INLINE_PROMPT_PROGRESS_LIGHT": A(fam("violet.bright")),
        "AI_INLAY_BUTTON_DEFAULT": A(f["text_secondary"], effect=fam("violet.normal")),
        "AI_INLAY_BUTTON_FOCUSED": A(f["text_primary"], effect=fam("violet.bright")),
        "AI_INLAY_BUTTON_HOVERED": A(f["text_primary"], effect=fam("violet.bright")),
        "INVISIBLE_INLAY_BUTTON": A(f["border"], effect=f["border_subtle"]),
        "COMPOSE_INVISIBLE_PORT_BUTTON": A(f["border"], effect=f["border"]),
        "LIVE_TEMPLATE_ATTRIBUTES": A(effect=fam("cyan.normal"), etype=BOXED),
        "LIVE_TEMPLATE_INACTIVE_SEGMENT": A(effect=f["text_disabled"], etype=BOXED),
        "BLINKING_HIGHLIGHTS_ATTRIBUTES": A(effect=f["frame"], etype=BOXED),
        "EVALUATED_EXPRESSION_ATTRIBUTES": A(bg=raised),
        "EVALUATED_EXPRESSION_EXECUTION_LINE_ATTRIBUTES": A(bg=hover),
        "NOT_TOP_FRAME_ATTRIBUTES": A(bg=d["info_bg"].hex),
        "INLINE_STACK_FRAMES": A(bg=d["hint_bg"].hex),
        "DEBUGGER_SMART_STEP_INTO_SELECTION": A(bg=r["selection.bg"], effect=fam("violet.bright"), etype=BOXED),
        "DEBUGGER_SMART_STEP_INTO_TARGET": A(bg=d["hint_bg"].hex),
        "SPY-JS.EXCEPTION": A(bg=d["diff_del_bg"].hex, etype=WAVE),
        "SPY-JS.FUNCTION_SCOPE": A(bg=raised, etype=WAVE),
        "SPY-JS.PROGRAM_SCOPE": A(bg=raised, etype=WAVE),
        "SPY-JS.PATH_LEVEL_ONE": A(bg=d["diff_add_bg"].hex, etype=WAVE),
    })
    for status, (fg, bg) in {"ERROR": (error, d["diff_del_bg"].hex), "SUCCESS": (r["status.success"], d["diff_add_bg"].hex),
                             "OTHER": (f["text_primary"], raised)}.items():
        attrs[f"KUBERNETES_POD_STATUS_{status}"] = A(fg, bg)
        attrs[f"COMPOSE_SERVICE_STATUS_{'NEUTRAL' if status == 'OTHER' else status}"] = A(fg, bg)
    attrs.update(terminal_attributes(palette))
    return attrs


def _hex(value: str) -> str:
    return value.removeprefix("#")


def build_editor_scheme(palette: Palette) -> str:
    lines = [f'<scheme name={quoteattr(palette.name)} version="142" parent_scheme="Darcula">', "  <colors>"]
    for name, value in editor_colors(palette).items():
        lines.append(f"    <option name={quoteattr(name)} value=\"{_hex(value)}\" />")
    lines += ["  </colors>", "  <attributes>"]
    keys = (("fg", "FOREGROUND"), ("bg", "BACKGROUND"), ("font", "FONT_TYPE"),
            ("effect", "EFFECT_COLOR"), ("etype", "EFFECT_TYPE"), ("stripe", "ERROR_STRIPE_COLOR"))
    for name, spec in editor_attributes(palette).items():
        lines += [f"    <option name={quoteattr(name)}>", "      <value>"]
        for key, xml_key in keys:
            if key in spec:
                value = spec[key]
                text = str(value) if isinstance(value, int) else _hex(value)
                lines.append(f'        <option name="{xml_key}" value="{text}" />')
        lines += ["      </value>", "    </option>"]
    lines += ["  </attributes>", "</scheme>"]
    return "\n".join(lines) + "\n"


def build_plugin_xml(palette: Palette) -> str:
    return f"""<idea-plugin>
  <id>{PLUGIN_ID}</id>
  <name>{palette.name}</name>
  <version>{PLUGIN_VERSION}</version>
  <vendor>{palette.name}</vendor>
  <description>Cool dark UI theme, editor scheme, terminal, and console colors generated from the {palette.name} palette.</description>
  <idea-version since-build="{SINCE_BUILD}" />
  <depends>com.intellij.modules.platform</depends>
  <extensions defaultExtensionNs="com.intellij">
    <themeProvider id="{THEME_ID}" path="{THEME_PATH}" targetUi="islands" />
  </extensions>
</idea-plugin>
"""


def build_plugin_files(palette: Palette) -> dict[str, str]:
    return {
        "META-INF/plugin.xml": build_plugin_xml(palette),
        THEME_PATH.lstrip("/"): json.dumps(build_theme_json(palette), indent=2) + "\n",
        SCHEME_PATH.lstrip("/"): build_editor_scheme(palette),
    }


def build_plugin_jar(palette: Palette) -> bytes:
    """Deterministic plugin jar: fixed order, timestamps, and permissions."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as jar:
        for name, text in build_plugin_files(palette).items():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            jar.writestr(info, text.encode("utf-8"))
    return buffer.getvalue()


SELECTIONS = {
    "laf": ("laf.xml", "LafManager", "laf", "themeId"),
    "scheme": ("colors.scheme.xml", "EditorColorsManagerImpl", "global_color_scheme", "name"),
}


def selected(kind: str, text: str | None) -> str | None:
    """Return the theme id or editor scheme named in `laf.xml` / `colors.scheme.xml` text."""
    if not text or not text.strip():
        return None
    _, component, tag, attr = SELECTIONS[kind]
    node = ET.fromstring(text).find(f"./component[@name='{component}']/{tag}")
    return node.get(attr) if node is not None else None


def select(kind: str, value: str, existing: str | None) -> str:
    """Return `laf.xml` / `colors.scheme.xml` text selecting `value`, keeping every other setting."""
    _, component, tag, attr = SELECTIONS[kind]
    root = ET.fromstring(existing) if existing and existing.strip() else ET.Element("application")
    node = root.find(f"./component[@name='{component}']")
    if node is None:
        node = ET.SubElement(root, "component", name=component)
    if kind == "laf":
        # Following the desktop's light/dark preference would switch straight back to Islands.
        node.set("autodetect", "false")
    child = node.find(tag)
    if child is None:
        child = ET.Element(tag)
        node.insert(0, child)
    child.attrib.clear()
    child.set(attr, value)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode") + "\n"


# IntelliJ 2026.3 warns at startup about any plugin whose update source it cannot identify.
# Facet Dusk names a local plugin repository, the installer's own file, as the plugin's source:
# never JetBrains Marketplace, where anyone could publish a plugin under the same id.
_SOURCES = ("PluginUpdateSources", "sources", "entry", "pluginId", "updateSource", "host")


def build_update_repository(palette: Palette, jar_uri: str) -> str:
    """A custom plugin repository listing only the installed theme plugin."""
    return (
        "<plugins>\n"
        f"  <plugin id={quoteattr(PLUGIN_ID)} url={quoteattr(jar_uri)} version={quoteattr(PLUGIN_VERSION)}>\n"
        f"    <idea-version since-build={quoteattr(SINCE_BUILD)} />\n"
        f"    <name>{palette.name}</name>\n"
        "  </plugin>\n"
        "</plugins>\n"
    )


def _source_entry(root: ET.Element, create: bool) -> tuple[ET.Element | None, ET.Element | None]:
    component, sources_tag, entry_tag, id_attr, _, _ = _SOURCES
    node = root.find(f"./component[@name='{component}']")
    if node is None and create:
        node = ET.SubElement(root, "component", name=component)
    sources = node.find(sources_tag) if node is not None else None
    if sources is None and create:
        sources = ET.SubElement(node, sources_tag)
    if sources is None:
        return None, None
    entry = next((e for e in sources.findall(entry_tag) if e.get(id_attr) == PLUGIN_ID), None)
    return sources, entry


def update_source(text: str | None) -> str | None:
    """The update source host recorded for the theme plugin in `pluginUpdateSources.xml`."""
    if not text or not text.strip():
        return None
    _, entry = _source_entry(ET.fromstring(text), create=False)
    node = entry.find(_SOURCES[4]) if entry is not None else None
    return node.get(_SOURCES[5]) if node is not None else None


def set_update_source(host: str | None, existing: str | None) -> str:
    """Return `pluginUpdateSources.xml` text with the theme plugin's source set, or removed when
    `host` is None, keeping every other plugin's entry."""
    root = ET.fromstring(existing) if existing and existing.strip() else ET.Element("application")
    sources, entry = _source_entry(root, create=host is not None)
    if host is None:
        if sources is not None and entry is not None:
            sources.remove(entry)
    else:
        if entry is None:
            entry = ET.SubElement(sources, _SOURCES[2], {_SOURCES[3]: PLUGIN_ID})
        for child in list(entry):
            entry.remove(child)
        ET.SubElement(entry, _SOURCES[4], {_SOURCES[5]: host})
    ET.indent(root, space="  ")
    # IntelliJ writes this file without a final newline; keep whichever ending it has.
    ending = "" if existing and not existing.endswith("\n") else "\n"
    return ET.tostring(root, encoding="unicode") + ending


def has_update_sources(text: str | None) -> bool:
    if not text or not text.strip():
        return False
    sources, _ = _source_entry(ET.fromstring(text), create=False)
    return sources is not None and len(sources) > 0


def user_scheme_name(palette: Palette) -> str:
    return f"_@user_{palette.name}"


def build_user_scheme(palette: Palette, carry_from: str | None = None) -> str:
    """Complete, editable copy of the editor scheme, as IntelliJ names a customized scheme.

    Fonts, line spacing, and other non-color settings of `carry_from` (the previous scheme)
    are kept, so switching schemes never resets the user's typography.
    """
    root = ET.fromstring(build_editor_scheme(palette))
    root.set("name", user_scheme_name(palette))
    meta = ET.Element("metaInfo")
    for key, value in (("ide", "idea"), ("originalScheme", palette.name)):
        ET.SubElement(meta, "property", name=key).text = value
    carried: list[ET.Element] = []
    if carry_from and carry_from.strip():
        source = ET.fromstring(carry_from)
        carried = [child for child in source if child.tag not in ("metaInfo", "colors", "attributes")]
    for idx, child in enumerate([meta, *carried]):
        root.insert(idx, child)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode") + "\n"


def resolve_partial_scheme(palette: Palette, text: str) -> str:
    """The complete scheme an IntelliJ partial save of the user scheme stands for.

    When IntelliJ saves a copy of a bundled scheme it may mark it `partialSave` and write only
    the colors and attributes that differ from the original, here the scheme in the theme
    plugin. Overlaying those on the original gives the scheme the IDE shows, in the layout
    `build_user_scheme` writes, so the two compare directly. Other text is returned unchanged.
    """
    root = ET.fromstring(text)
    meta = root.find("metaInfo")
    props = {p.get("name"): p.text for p in meta.iter("property")} if meta is not None else {}
    if props.get("partialSave") != "true" or props.get("originalScheme") != palette.name:
        return text
    root.remove(meta)
    meta = ET.Element("metaInfo")
    for key, value in (("ide", "idea"), ("originalScheme", palette.name)):
        ET.SubElement(meta, "property", name=key).text = value
    root.insert(0, meta)
    original = ET.fromstring(build_editor_scheme(palette))
    for tag in ("colors", "attributes"):
        merged = original.find(tag)
        own = root.find(tag)
        if own is not None:
            overrides = {option.get("name"): option for option in own.findall("option")}
            for idx, option in enumerate(list(merged) if merged is not None else []):
                if option.get("name") in overrides:
                    merged[idx] = overrides.pop(option.get("name"))
            if merged is None:
                merged = ET.Element(tag)
            merged.extend(overrides.values())
            root.remove(own)
        if merged is not None:
            root.append(merged)
    return ET.tostring(root, encoding="unicode")
