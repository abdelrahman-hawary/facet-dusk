"""Build determinism, palette-only invariant, syntax validity, and IDE scoping tests."""

import configparser
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

from facet_dusk.color import hex_to_rgb, rgb_csv, rgb_to_hex
from facet_dusk.palette import Palette
from facet_dusk.targets import build_all, update_idea_icls

HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b")
TC_RE = re.compile(r"[34]8;2;(\d+);(\d+);(\d+)")
INI_RGB_RE = re.compile(r"^(?:Color|CustomCursorColor|CustomCursorTextColor|SearchLineColor)=(\d+),(\d+),(\d+)$", re.M)


def extract_colors(text: str) -> set[str]:
    colors = {m.upper() for m in HEX_RE.findall(text)}
    colors |= {rgb_to_hex(*map(int, m)) for m in TC_RE.findall(text)}
    colors |= {rgb_to_hex(*map(int, m)) for m in INI_RGB_RE.findall(text)}
    return colors


class BuildTargetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.palette = Palette()

    def test_deterministic_build_and_palette_only_colors(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-build-a-") as dir_a, \
             tempfile.TemporaryDirectory(prefix="facet-dusk-build-b-") as dir_b:
            out_a, out_b = Path(dir_a), Path(dir_b)
            files_a = build_all(self.palette, out_a)
            files_b = build_all(self.palette, out_b)

            rels_a = [p.relative_to(out_a) for p in files_a]
            rels_b = [p.relative_to(out_b) for p in files_b]
            self.assertEqual(rels_a, rels_b)

            for rel in rels_a:
                self.assertEqual(
                    hashlib.sha256((out_a / rel).read_bytes()).hexdigest(),
                    hashlib.sha256((out_b / rel).read_bytes()).hexdigest(),
                    f"Non-deterministic output for {rel}",
                )

            allowed = self.palette.allowed_hexes()
            for rel in rels_a:
                path = out_a / rel
                if path.name in ("palette.tsv", "palette-resolved.json"):
                    continue
                text = path.read_text(encoding="utf-8")
                found = extract_colors(text)
                if found:
                    stray = sorted(found - allowed)
                    self.assertEqual(stray, [], f"Off-palette colors in {rel}: {stray}")

            self._check_konsole(out_a)
            self._check_bat(out_a)
            self._check_git(out_a)
            self._check_zed(out_a)
            self._check_bash_syntax(out_a)

    def test_build_preserves_unrelated_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            note = root / "user-note"
            note.write_text("keep")
            build_all(self.palette, root)
            self.assertEqual(note.read_text(), "keep")

    def _check_konsole(self, out: Path) -> None:
        scheme = configparser.ConfigParser()
        scheme.read(out / "konsole" / f"{self.palette.slug}.colorscheme", encoding="utf-8")
        self.assertEqual(scheme["Foreground"]["Color"], ",".join(map(str, hex_to_rgb(self.palette.foundation["text_primary"]))))
        self.assertEqual(scheme["ForegroundIntense"]["Color"], ",".join(map(str, hex_to_rgb(self.palette.foundation["text_intense"]))))
        for i, hex_val in enumerate(self.palette.ansi):
            sec = f"Color{i % 8}" + ("Intense" if i >= 8 else "")
            self.assertEqual(scheme[sec]["Color"], ",".join(map(str, hex_to_rgb(hex_val))))
        prof = configparser.ConfigParser()
        prof.read(out / "konsole" / "profile-overrides.ini", encoding="utf-8")
        self.assertEqual(prof["Appearance"]["ColorScheme"], self.palette.slug)
        self.assertEqual(prof["Scrolling"]["SearchLineColor"], rgb_csv(self.palette.roles["search.current_bg"]))
        self.assertNotIn("General", prof)
        self.assertNotIn("CursorShape", prof["Cursor Options"])

    def _check_bat(self, out: Path) -> None:
        tm_path = out / "bat" / f"{self.palette.slug}.tmTheme"
        root = ET.parse(tm_path).getroot()
        self.assertEqual(root.tag, "plist")

    def _check_git(self, out: Path) -> None:
        git_cfg = out / "git" / "facet-dusk.gitconfig"
        new_val = subprocess.check_output(
            ["git", "config", "--file", str(git_cfg), "--get", "color.diff.new"],
            text=True,
        ).strip()
        self.assertEqual(new_val, f"{self.palette.roles['git.new_fg']} {self.palette.roles['git.new_bg']}")
        graph_val = subprocess.check_output(
            ["git", "config", "--file", str(git_cfg), "--get", "log.graphColors"],
            text=True,
        ).strip()
        self.assertEqual(graph_val.count("#"), 5)

    def _check_zed(self, out: Path) -> None:
        zed_data = json.loads((out / "zed" / "facet-dusk.json").read_text(encoding="utf-8"))
        self.assertEqual(len(zed_data["themes"]), 1)
        style = zed_data["themes"][0]["style"]
        self.assertEqual(style["editor.line_number"], self.palette.foundation["gutter"])
        self.assertEqual(style["editor.background"], self.palette.foundation["canvas"])
        self.assertEqual(style["syntax"]["string"]["color"], self.palette.roles["code.string"])
        self.assertEqual(style["terminal.ansi.yellow"], self.palette.ansi[3])
        allowed = self.palette.allowed_hexes()
        flat_colors = [v for v in style.values() if isinstance(v, str) and v.startswith("#")]
        flat_colors += style["accents"]
        flat_colors += [c for p in style["players"] for c in p.values()]
        flat_colors += [s["color"] for s in style["syntax"].values()]
        stray = sorted({c[:7].upper() for c in flat_colors} - allowed)
        self.assertEqual(stray, [])

    def _check_bash_syntax(self, out: Path) -> None:
        for script in (
            out / "bash" / "colors.sh",
            out / "bash" / "facet-dusk.sh",
            out / "bin" / "facet-dusk-palette",
        ):
            proc = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_idea_icls_preserves_editor_and_is_idempotent(self) -> None:
        sample_xml = (
            '<scheme name="Custom Editor" version="142" parent_scheme="Darcula">\n'
            '  <colors>\n'
            '    <option name="SELECTION_BACKGROUND" value="214283" />\n'
            '    <option name="CARET_ROW_COLOR" value="1f1f28" />\n'
            '  </colors>\n'
            '  <attributes>\n'
            '    <option name="TEXT">\n'
            '      <value>\n'
            '        <option name="FOREGROUND" value="bcbec4" />\n'
            '      </value>\n'
            '    </option>\n'
            '  </attributes>\n'
            '</scheme>\n'
        )
        updated = update_idea_icls(sample_xml, self.palette)
        self.assertEqual(update_idea_icls(updated, self.palette), updated)

        root = ET.fromstring(updated)
        self.assertEqual(root.find("./colors/option[@name='SELECTION_BACKGROUND']").get("value"), "214283")
        self.assertEqual(root.find("./colors/option[@name='CARET_ROW_COLOR']").get("value"), "1f1f28")
        self.assertEqual(root.find("./attributes/option[@name='TEXT']/value/option").get("value"), "bcbec4")

        fg = root.find("./colors/option[@name='BLOCK_TERMINAL_DEFAULT_FOREGROUND']").get("value")
        self.assertEqual(f"#{fg.upper()}", self.palette.foundation["text_primary"])
        yellow = root.find("./attributes/option[@name='CONSOLE_YELLOW_OUTPUT']/value/option[@name='FOREGROUND']").get("value")
        self.assertEqual(f"#{yellow.upper()}", self.palette.ansi[3])


if __name__ == "__main__":
    unittest.main()
