"""Color-science, gamut, contrast, design-policy, and SSOT invariants for Facet Dusk."""

import itertools
import unittest

from facet_dusk.color import (
    delta_e_ok,
    hex_to_rgb,
    max_srgb_chroma,
    nearest_xterm256,
    relative_chroma,
    srgb_to_oklch,
    wcag_contrast,
)
from facet_dusk.palette import Palette
from facet_dusk.zed import STATUS_REFS, UI_REFS

# OKLCH hue band that reads as orange, amber, yellow, or olive. Facet Dusk stays out of it.
WARM_BAND = (20.0, 140.0)
# Nothing is lighter than this: above it, cool tones read as near-white on black.
LIGHTNESS_CEILING = 0.85


class PaletteScienceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.palette = Palette()
        cls.canvas = cls.palette.foundation["canvas"]

    def test_identity_and_unclipped_gamut(self) -> None:
        self.assertEqual(self.palette.name, "Facet Dusk")
        self.assertEqual(self.palette.slug, "FacetDusk")
        from facet_dusk import VERSION
        self.assertEqual(self.palette.version, VERSION)
        self.assertEqual(len(set(self.palette.ansi)), 16)
        self.assertEqual(
            set(self.palette.families),
            {"cyan", "aqua", "sapphire", "amethyst", "violet", "magenta", "mint", "emerald"},
        )

        for fam, tiers in self.palette.families.items():
            for tier, hex_color in tiers.items():
                channels = hex_to_rgb(hex_color)
                self.assertTrue(
                    all(1 <= c <= 254 for c in channels),
                    f"{fam}.{tier} ({hex_color}) sits on sRGB channel edge {channels}",
                )

    def test_every_color_stays_cool_and_purposeful(self) -> None:
        colors = {f"{fam}.{tier}": hex_val for fam, tiers in self.palette.families.items()
                  for tier, hex_val in tiers.items()}
        # The canvas is pure black by design. Every other color, the text ramp and surfaces included,
        # is a cool hue: no gray, silver, white, or near-white anywhere.
        self.assertEqual(self.canvas, "#000000")
        colors.update({f"@{k}": v for k, v in self.palette.foundation.items() if k != "canvas"})
        colors.update({f"~{k}": spec.hex for k, spec in self.palette.derived.items()})
        for name, hex_color in colors.items():
            lightness, chroma, hue = srgb_to_oklch(hex_color)
            self.assertFalse(WARM_BAND[0] <= hue <= WARM_BAND[1], f"{name} {hex_color} is warm (h={hue:.0f})")
            # Relative chroma is the share of the sRGB gamut used at that lightness and hue, so the
            # floor means the same thing for a dark surface and for light text.
            share = relative_chroma(hex_color)
            self.assertGreaterEqual(share, 0.25, f"{name} {hex_color} reads as gray ({share:.2f})")
            if lightness >= 0.45:
                self.assertGreaterEqual(share, 0.35, f"{name} {hex_color} reads as silver ({share:.2f})")
                self.assertGreaterEqual(chroma, 0.07, f"{name} {hex_color} reads as silver (C={chroma:.3f})")
            self.assertLessEqual(lightness, LIGHTNESS_CEILING, f"{name} {hex_color} is near-white")

        normal_ls = []
        for fam, tiers in self.palette.families.items():
            for tier, hex_color in tiers.items():
                lightness, chroma, hue = srgb_to_oklch(hex_color)
                # Deep and saturated: near the sRGB chroma limit for the hue, unless the neon cap
                # already holds it back. Never neon, never glaring.
                self.assertTrue(
                    chroma >= 0.2 or chroma >= 0.88 * max_srgb_chroma(lightness, hue),
                    f"{fam}.{tier} {hex_color} is washed out ({relative_chroma(hex_color):.2f} of the gamut)",
                )
                self.assertLessEqual(chroma, 0.215, f"{fam}.{tier} is neon")
                self.assertLessEqual(lightness, 0.77, f"{fam}.{tier} glares")
            normal_ls.append(srgb_to_oklch(tiers["normal"])[0])
            self.assertTrue(0.65 <= normal_ls[-1] <= 0.71, f"{fam} normal tier leaves the lightness band")
        # Balanced luminosity: no family outshines the others.
        self.assertLessEqual(max(normal_ls) - min(normal_ls), 0.05)

        refs = [*self.palette.role_refs.values(), *self.palette.ansi_refs]
        refs += [ref for ref in UI_REFS.values() if ref] + [ref for spec in STATUS_REFS.values() for ref in spec]
        used = {ref.split("/")[0].split(".")[0] for ref in refs}
        self.assertEqual(set(self.palette.families) - used, set(), "every family needs a role")
        self.assertEqual({f"@{k}" for k in self.palette.foundation} - used, set(), "every token needs a role")

    def test_ansi_semantics(self) -> None:
        ansi = self.palette.ansi
        fam = self.palette.families
        self.assertEqual(ansi[1], fam["magenta"]["normal"])
        self.assertEqual(ansi[2], fam["emerald"]["normal"])
        self.assertEqual(self.palette.roles["status.warning"], ansi[11])
        # Warning, error, and violet slots stay apart even though they share the cool end.
        for slot in (3, 11):
            for neighbor in (1, 5, 9, 13):
                self.assertGreaterEqual(delta_e_ok(ansi[slot], ansi[neighbor]), 7.0)
        # ANSI 0 paints a visible raised panel while still reading as "black".
        self.assertTrue(1.3 <= wcag_contrast(ansi[0], self.canvas) <= 2.0)

    def test_neutral_ansi_slots_keep_a_chromatic_text_hierarchy(self) -> None:
        for slot in (7, 8, 15):
            hex_color = self.palette.ansi[slot]
            _, chroma, hue = srgb_to_oklch(hex_color)
            # The "white" and "bright black" slots are periwinkle, never silver, gray, or white,
            # and stay quieter than the accents.
            self.assertTrue(0.07 <= chroma <= 0.11, f"ANSI {slot} chroma {chroma:.3f}")
            self.assertGreaterEqual(relative_chroma(hex_color), 0.45, f"ANSI {slot} reads as silver")
            self.assertTrue(270 <= hue <= 290)
        lightness = [srgb_to_oklch(self.palette.ansi[s])[0] for s in (8, 7, 15)]
        self.assertEqual(lightness, sorted(lightness))
        self.assertLessEqual(wcag_contrast(self.palette.ansi[15], self.canvas), 13.0)

    def test_wcag_contrast_tiers(self) -> None:
        for idx, color in enumerate(self.palette.ansi):
            if idx != 0:
                self.assertGreaterEqual(wcag_contrast(color, self.canvas), 4.9, f"ANSI {idx}")

        for fam, tiers in self.palette.families.items():
            self.assertGreaterEqual(wcag_contrast(tiers["normal"], self.canvas), 6.0, fam)
            self.assertGreaterEqual(wcag_contrast(tiers["bright"], self.canvas), 8.0, fam)
            self.assertGreaterEqual(wcag_contrast(self.palette.faint(tiers["normal"]), self.canvas), 3.5, fam)
            l_norm, _, _ = srgb_to_oklch(tiers["normal"])
            l_bright, _, _ = srgb_to_oklch(tiers["bright"])
            self.assertGreaterEqual(l_bright - l_norm, 0.05, f"{fam} bright step")

        found = self.palette.foundation
        self.assertGreaterEqual(wcag_contrast(found["gutter"], found["surface"]), 4.5)
        self.assertGreaterEqual(wcag_contrast(found["frame"], self.canvas), 3.0, "UI component contrast")
        # Long-session comfort on pure black: body text well above AAA, but below the glare range
        # where light text halos against the canvas.
        self.assertTrue(10.5 <= wcag_contrast(found["text_primary"], self.canvas) <= 12.0)
        self.assertGreaterEqual(wcag_contrast(found["text_primary"], found["selection"]), 7.0)
        self.assertGreaterEqual(wcag_contrast(found["text_secondary"], self.canvas), 7.0)
        self.assertGreaterEqual(wcag_contrast(found["text_muted"], self.canvas), 4.8)
        self.assertGreaterEqual(wcag_contrast(found["text_muted"], found["surface"]), 4.5)
        for prefix in ("grep.match", "less.standout", "search.current"):
            ratio = wcag_contrast(self.palette.roles[f"{prefix}_fg"], self.palette.roles[f"{prefix}_bg"])
            self.assertGreaterEqual(ratio, 7.0)
        self.assertGreaterEqual(delta_e_ok(found["search_current"], found["search"]), 8.0)
        self.assertGreaterEqual(wcag_contrast(self.canvas, self.palette.roles["konsole.cursor"]), 8.0)

        for fg_role, bg_role in (
            ("git.old_fg", "git.old_bg"),
            ("git.new_fg", "git.new_bg"),
            ("grep.match_fg", "grep.match_bg"),
            ("selection.fg", "selection.bg"),
            ("search.fg", "search.bg"),
            ("search.current_fg", "search.current_bg"),
            ("syntax.comment", "syntax.line_highlight"),
            ("syntax.text", "syntax.line_highlight"),
            ("tmux.window_active_fg", "tmux.window_active_bg"),
            ("tmux.window_inactive_fg", "tmux.status_bg"),
            ("files.alert_fg", "files.alert_bg"),
        ):
            ratio = wcag_contrast(self.palette.roles[fg_role], self.palette.roles[bg_role])
            self.assertGreaterEqual(ratio, 4.5, f"{fg_role} on {bg_role}: {ratio:.2f}")

    def test_search_band_retains_contrast_in_indexed_terminals(self) -> None:
        _, foreground = nearest_xterm256(self.palette.roles["grep.match_fg"])
        _, background = nearest_xterm256(self.palette.roles["grep.match_bg"])
        self.assertGreaterEqual(wcag_contrast(foreground, background), 4.5)

    def test_perceptual_separation(self) -> None:
        fams = self.palette.families
        texts = {k: self.palette.foundation[k] for k in ("text_primary", "text_secondary", "text_muted")}
        for tier, floor in (("normal", 8.0), ("bright", 6.5)):
            for a, b in itertools.combinations(fams, 2):
                dist = delta_e_ok(fams[a][tier], fams[b][tier])
                self.assertGreaterEqual(dist, floor, f"{a} <-> {b} ({tier}) too close: dE_OK={dist:.2f}")
        for name, text in texts.items():
            for fam, tiers in fams.items():
                self.assertGreaterEqual(delta_e_ok(text, tiers["normal"]), 8.5, f"{name} <-> {fam}")
        for a, b in itertools.combinations(texts, 2):
            self.assertGreaterEqual(delta_e_ok(texts[a], texts[b]), 8.5, f"{a} <-> {b}")


if __name__ == "__main__":
    unittest.main()
