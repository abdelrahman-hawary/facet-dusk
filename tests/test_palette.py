"""Color-science, gamut, contrast, and SSOT invariants for Facet Dusk."""

import unittest

from facet_dusk.color import (
    delta_e_ok,
    hex_to_rgb,
    nearest_xterm256,
    srgb_to_oklch,
    wcag_contrast,
)
from facet_dusk.palette import Palette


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

        for fam, tiers in self.palette.families.items():
            for tier, hex_color in tiers.items():
                channels = hex_to_rgb(hex_color)
                self.assertTrue(
                    all(1 <= c <= 254 for c in channels),
                    f"{fam}.{tier} ({hex_color}) sits on sRGB channel edge {channels}",
                )

    def test_ansi_warning_slot_is_distinct_from_red_and_violet(self) -> None:
        for slot in (3, 11):
            _, _, hue = srgb_to_oklch(self.palette.ansi[slot])
            self.assertTrue(333 <= hue <= 353)
            for neighboring_slot in (1, 5, 9, 13):
                self.assertGreaterEqual(delta_e_ok(self.palette.ansi[slot], self.palette.ansi[neighboring_slot]), 9)
        self.assertEqual(self.palette.roles["status.warning"], self.palette.ansi[11])

    def test_neutral_ansi_slots_keep_a_chromatic_text_hierarchy(self) -> None:
        for slot in (7, 8, 15):
            _, chroma, hue = srgb_to_oklch(self.palette.ansi[slot])
            self.assertGreaterEqual(chroma, 0.075)
            self.assertTrue(265 <= hue <= 302)
        self.assertLessEqual(wcag_contrast(self.palette.ansi[15], self.canvas), 12.5)

    def test_wcag_contrast_tiers(self) -> None:
        for idx, color in enumerate(self.palette.ansi):
            if idx != 0:
                self.assertGreaterEqual(wcag_contrast(color, self.canvas), 4.9, f"ANSI {idx}")

        for fam, tiers in self.palette.families.items():
            self.assertGreaterEqual(wcag_contrast(tiers["normal"], self.canvas), 5.0, fam)
            self.assertGreaterEqual(wcag_contrast(tiers["bright"], self.canvas), 6.8, fam)
            self.assertGreaterEqual(wcag_contrast(self.palette.faint(tiers["normal"]), self.canvas), 3.5, fam)
            l_norm, _, _ = srgb_to_oklch(tiers["normal"])
            l_bright, _, _ = srgb_to_oklch(tiers["bright"])
            self.assertGreaterEqual(l_bright - l_norm, 0.065, f"{fam} bright step")

        found = self.palette.foundation
        self.assertGreaterEqual(wcag_contrast(found["gutter"], found["surface"]), 4.5)
        _, c_primary, _ = srgb_to_oklch(found["text_primary"])
        self.assertGreaterEqual(c_primary, 0.08, "text_primary must remain visibly chromatic, not gray")
        self.assertGreaterEqual(wcag_contrast(found["text_primary"], self.canvas), 9.5)
        self.assertGreaterEqual(wcag_contrast(found["text_primary"], found["selection"]), 7.5)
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
        ):
            ratio = wcag_contrast(self.palette.roles[fg_role], self.palette.roles[bg_role])
            self.assertGreaterEqual(ratio, 4.5, f"{fg_role} on {bg_role}: {ratio:.2f}")

    def test_search_band_retains_contrast_in_indexed_terminals(self) -> None:
        _, foreground = nearest_xterm256(self.palette.roles["grep.match_fg"])
        _, background = nearest_xterm256(self.palette.roles["grep.match_bg"])
        self.assertGreaterEqual(wcag_contrast(foreground, background), 4.5)

    def test_perceptual_separation(self) -> None:
        pool = {
            **{f: tiers["normal"] for f, tiers in self.palette.families.items()},
            "text_primary": self.palette.foundation["text_primary"],
            "text_secondary": self.palette.foundation["text_secondary"],
            "text_muted": self.palette.foundation["text_muted"],
        }
        names = list(pool)
        for i, a in enumerate(names):
            for b in names[i + 1 :]:
                dist = delta_e_ok(pool[a], pool[b])
                self.assertGreaterEqual(dist, 10.0, f"{a} <-> {b} too close: dE_OK={dist:.2f}")


if __name__ == "__main__":
    unittest.main()
