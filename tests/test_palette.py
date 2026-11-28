"""Color-science, gamut, contrast, and SSOT invariants for Facet Dusk."""

import unittest

from facet_dusk.color import (
    delta_e_ok,
    hex_to_rgb,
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

    def test_ansi_yellow_vs_magenta_separation(self) -> None:
        # ANSI 3 (Yellow slot) must be rich Copper/Burnt Orange; ANSI 5 (Magenta) must be Amethyst.
        _, _, h_red = srgb_to_oklch(self.palette.ansi[1])
        _, _, h_copper = srgb_to_oklch(self.palette.ansi[3])
        _, _, h_magenta = srgb_to_oklch(self.palette.ansi[5])
        self.assertGreaterEqual(h_copper, 42.0)
        self.assertLessEqual(h_copper, 58.0)
        self.assertGreaterEqual(h_magenta, 290.0)
        self.assertLessEqual(h_magenta, 320.0)
        hue_diff_mag = abs(h_magenta - h_copper)
        self.assertGreaterEqual(min(hue_diff_mag, 360.0 - hue_diff_mag), 90.0)
        hue_diff_red = abs(h_copper - h_red)
        self.assertGreaterEqual(min(hue_diff_red, 360.0 - hue_diff_red), 28.0)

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
        self.assertGreaterEqual(wcag_contrast(found["text_primary"], self.canvas), 10.5)
        self.assertGreaterEqual(wcag_contrast(found["text_primary"], found["selection"]), 8.0)
        self.assertGreaterEqual(wcag_contrast(found["text_secondary"], self.canvas), 7.0)
        self.assertGreaterEqual(wcag_contrast(found["text_muted"], self.canvas), 4.8)
        self.assertGreaterEqual(wcag_contrast(found["text_muted"], found["surface"]), 4.5)
        self.assertGreaterEqual(wcag_contrast(found["text_intense"], found["search"]), 10.0)
        self.assertGreaterEqual(wcag_contrast(found["text_intense"], found["search_current"]), 10.0)
        self.assertGreaterEqual(wcag_contrast(self.canvas, self.palette.roles["konsole.cursor"]), 8.0)

        for fg_role, bg_role in (
            ("git.old_fg", "git.old_bg"),
            ("git.new_fg", "git.new_bg"),
            ("grep.match_fg", "grep.match_bg"),
            ("selection.fg", "selection.bg"),
            ("search.fg", "search.bg"),
            ("search.fg", "search.current_bg"),
            ("syntax.comment", "syntax.line_highlight"),
            ("syntax.text", "syntax.line_highlight"),
        ):
            ratio = wcag_contrast(self.palette.roles[fg_role], self.palette.roles[bg_role])
            self.assertGreaterEqual(ratio, 4.5, f"{fg_role} on {bg_role}: {ratio:.2f}")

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
