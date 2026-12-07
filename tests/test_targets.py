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
import zipfile

from facet_dusk.color import hex_to_rgb, relative_chroma, rgb_csv, rgb_to_hex, srgb_to_oklch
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
                if path.name in ("palette.tsv", "palette-resolved.json") or path.suffix == ".jar":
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
            self._check_tmux(out_a)
            self._check_jetbrains(out_a)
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
        self.assertEqual(graph_val.count("#"), 6)

    def _check_tmux(self, out: Path) -> None:
        conf = (out / "tmux" / "facet-dusk.tmux.conf").read_text(encoding="utf-8")
        self.assertIn("client_prefix", conf)
        self.assertIn("pane_in_mode", conf)
        self.assertNotRegex(conf, r"^\s*(bind|unbind|set\S* .*(prefix|mouse|escape-time))", "theme must not change behavior")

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

    def _check_jetbrains(self, out: Path) -> None:
        with zipfile.ZipFile(out / "jetbrains" / "facet-dusk-theme.jar") as jar:
            self.assertEqual({i.date_time for i in jar.infolist()}, {(1980, 1, 1, 0, 0, 0)})
            plugin = ET.fromstring(jar.read("META-INF/plugin.xml"))
            provider = plugin.find("./extensions/themeProvider")
            theme = json.loads(jar.read(provider.get("path").lstrip("/")))
            scheme = ET.fromstring(jar.read(theme["editorScheme"].lstrip("/")))
        self.assertEqual(theme["parentTheme"], "Islands Dark")
        self.assertEqual(scheme.get("name"), self.palette.name)
        self.assertNotIn(self.palette.version, json.dumps(theme), "installed bytes must not change per release")

        # Every UI reference resolves, and every color stays cool: derived ramps may mix
        # palette colors, but nothing may drift into the warm band, turn gray, or approach white.
        names = set(theme["colors"])
        colors: list[tuple[str, str]] = []
        def walk(node, path):
            if isinstance(node, dict):
                for key, value in node.items():
                    walk(value, f"{path}.{key}")
            elif isinstance(node, str):
                border = re.fullmatch(r"\d+,\d+,\d+,\d+,(#[0-9A-Fa-f]{6,8})", node)
                if node.startswith("#") or border:
                    colors.append((path, border.group(1) if border else node))
                else:
                    self.assertIn(node, names, f"{path} references an unknown color")
        # Chrome that Islands colors with literal values, and badge dots no bundled theme sets.
        for key in ("Window.undecorated.border", "TrialWidget.Default.borderColor", "IconBadge.errorBackground",
                    "IconBadge.warningBackground"):
            self.assertIn(key, theme["ui"])
        # ExperimentalDark's own step names, which Islands Dark inherits, resolve to Facet Dusk too.
        self.assertTrue({"Gray6", "Gray14", "Red7", "Yellow6"} <= names)
        walk(theme["colors"], "colors")
        walk(theme["ui"], "ui")
        walk(theme["icons"]["ColorPalette"], "icons")
        for option in scheme.iter("option"):
            value = option.get("value", "")
            if re.fullmatch(r"[0-9A-Fa-f]{6}(?:[0-9A-Fa-f]{2})?", value) and option.get("name") not in ("FONT_TYPE", "EFFECT_TYPE"):
                colors.append((option.get("name"), "#" + value))
        for path, value in colors:
            hex_color = value[:7].upper()
            lightness, chroma, hue = srgb_to_oklch(hex_color)
            self.assertFalse(chroma > 0.02 and 20 <= hue <= 140, f"{path} {value} is warm")
            self.assertLess(max(hex_to_rgb(hex_color)), 255, f"{path} {value} is pure white")
            self.assertLessEqual(lightness, 0.85, f"{path} {value} is near-white")
            # Tones dark enough to read as black are exempt; everything lighter keeps a clear hue.
            if lightness >= 0.2:
                self.assertGreaterEqual(relative_chroma(hex_color), 0.25, f"{path} {value} is gray")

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
