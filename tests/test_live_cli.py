"""Empirical tests running real installed CLI applications against built artifacts."""

import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import unittest

from facet_dusk.color import bg_truecolor, fg_truecolor
from facet_dusk.palette import Palette
from facet_dusk.targets import build_all, sgr_param

ANSI_ESCAPE_RE = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")


class LiveCliVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.palette = Palette()
        cls.roles = cls.palette.roles

    def test_truecolor_and_256_pipeline(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-cli-") as tmp:
            root = Path(tmp)
            dist = root / "dist"
            build_all(self.palette, dist)

            proj = root / "Workspaces" / "alpha" / "beta" / "gamma" / "delta"
            proj.mkdir(parents=True)
            (proj / "service.py").write_text(
                "from dataclasses import dataclass\n"
                "@dataclass\n"
                "class Item:\n"
                "    name: str\n"
                "    count: int = 1\n"
                "    def greet(self) -> str:\n"
                "        return f'hello {self.name}'\n"
            )
            (proj / "app.ts").write_text("export function run(port: number): boolean {\n  return port > 0;\n}\n")
            (proj / "Main.java").write_text("public class Main {\n  @Override public String toString() { return \"ok\"; }\n}\n")
            (proj / "data.json").write_text('{"service": "facet-dusk", "port": 8080, "ok": true}\n')
            (proj / "config.yaml").write_text("service:\n  port: 8080\n  mode: strict\n")
            (proj / "app.log").write_text("INFO booted\nWARN retrying\nERROR failed\n")
            (proj / "run.sh").write_text("#!/bin/sh\necho ok\n")
            (proj / "run.sh").chmod(0o755)

            git = ["git", "-C", str(proj)]
            subprocess.run(git + ["init", "-q"], check=True)
            subprocess.run(git + ["add", "app.log"], check=True)
            subprocess.run(
                git + ["-c", "user.name=Test", "-c", "user.email=t@example.invalid", "commit", "-qm", "init"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            (proj / "app.log").write_text("INFO booted\nWARN retrying\nERROR recovered\n")

            bat_cfg = root / "batcfg"
            (bat_cfg / "themes").mkdir(parents=True)
            shutil.copyfile(dist / "bat" / f"{self.palette.slug}.tmTheme", bat_cfg / "themes" / f"{self.palette.slug}.tmTheme")
            bat_env = {k: v for k, v in os.environ.items()
                       if not k.startswith(("_FACET_DUSK", "FACET_DUSK", "JQ_COLORS", "LS_COLORS", "GREP_COLORS",
                                            "LESS_TERMCAP", "BAT_", "RIPGREP_"))}
            bat_env.update(BAT_CONFIG_DIR=str(bat_cfg), BAT_CACHE_PATH=str(root / "batcache"))
            subprocess.run(["bat", "cache", "--build"], env=bat_env, cwd="/", check=True, capture_output=True)

            sh_src = shlex.quote(str(dist / "bash" / "facet-dusk.sh"))
            git_inc = shlex.quote(str(dist / "git" / "facet-dusk.gitconfig"))
            pal_bin = shlex.quote(str(dist / "bin" / "facet-dusk-palette"))
            cmds = (
                f". {sh_src}\n"
                "_FACET_DUSK_T0=${EPOCHREALTIME/[.,]/}\nfalse\n_facet_dusk_prompt\n"
                "[[ $? == 1 && $_FACET_DUSK_L1 == *'✗ 1'* ]] || exit 12\n"
                "_facet_dusk_prompt\n[[ $_FACET_DUSK_L1 != *'✗'* ]] || exit 13\n"
                "_FACET_DUSK_T0=${EPOCHREALTIME/[.,]/}\n(exit 130)\n_facet_dusk_prompt\n"
                "[[ $_FACET_DUSK_L1 == *'✗ 130 INT'* ]] || exit 14\n"
                "ls --color=always -la\n"
                "tree -L 1\n"
                "jq -C . data.json\n"
                "grep --color=always ERROR app.log\n"
                "rg --color=always ERROR app.log\n"
                "bat --color=always --paging=never --style=numbers service.py app.ts Main.java data.json config.yaml\n"
                f"git -c include.path={git_inc} --no-pager diff --color=always app.log\n"
                f"{pal_bin}\n"
                "printf '%sBAND%s\\n' \"$LESS_TERMCAP_so\" \"$LESS_TERMCAP_se\"\n"
                "printf 'BAT=%s\\n' \"$BAT_THEME\"\n"
            )
            shell = "bash --noprofile --norc -ic " + shlex.quote(cmds)
            for colorterm in ("truecolor", ""):
                env = dict(
                    bat_env,
                    HOME=str(root),
                    COLORTERM=colorterm,
                    TERM="xterm-256color",
                    HISTFILE="/dev/null",
                )
                raw = subprocess.check_output(["script", "-eqc", shell, "/dev/null"], cwd=str(proj), env=env)
                plain = ANSI_ESCAPE_RE.sub(b"", raw)
                self.assertIn(b"greet", plain)
                self.assertIn(b"port: number", plain)
                self.assertIn(b"@Override", plain)
                self.assertIn(b"ERROR recovered", plain)
                key_color = sgr_param(self.palette, self.roles["jq.key"], "fg", "tc" if colorterm else "256")
                self.assertIn(f'\x1b[0;{key_color}m"service"'.encode(), raw)
                if colorterm:
                    grep_band = (fg_truecolor(self.roles["grep.match_fg"]) + ";" + bg_truecolor(self.roles["grep.match_bg"])).encode()
                    self.assertIn(b"\x1b[" + grep_band + b"m", raw)
                    self.assertIn(fg_truecolor(self.roles["syntax.keyword"]).encode(), raw)
                    self.assertIn(fg_truecolor(self.roles["syntax.decorator"]).encode(), raw)
                    self.assertIn(bg_truecolor(self.roles["less.standout_bg"]).encode() + b"mBAND", raw)
                    self.assertIn(f"BAT={self.palette.slug}".encode(), plain)
                else:
                    self.assertIn(b"\x1b[38;5;", raw)
                    self.assertIn(b"BAT=ansi", plain)

    def test_prompt_context_segments(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-ctx-") as tmp:
            root = Path(tmp)
            dist = root / "dist"
            build_all(self.palette, dist)
            real_git = shutil.which("git")
            repo = root / "spectra"
            deep = repo / "web" / "src" / "lib" / "color"
            deep.mkdir(parents=True)
            plain = root / "notes"
            plain.mkdir()
            locked = root / "locked"
            locked.mkdir()

            def git(*args: str) -> subprocess.CompletedProcess:
                return subprocess.run(
                    [real_git, "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=t@example.invalid", *args],
                    capture_output=True,
                )

            git("init", "-q", "-b", "main")
            (repo / "a.txt").write_text("base\n")
            git("add", "a.txt")
            git("commit", "-qm", "base")
            (repo / "a.txt").write_text("stashed\n")
            git("stash", "-q")
            git("checkout", "-qb", "feature")
            (repo / "a.txt").write_text("feature\n")
            git("commit", "-qam", "feature")
            git("checkout", "-q", "main")
            (repo / "a.txt").write_text("main\n")
            git("commit", "-qam", "main")
            git("checkout", "-q", "feature")
            self.assertNotEqual(git("rebase", "main").returncode, 0, "the rebase should stop on a conflict")
            (repo / "new.txt").write_text("untracked\n")

            # A logging shim proves the prompt starts no `git` process outside a repository.
            shim = root / "shim"
            shim.mkdir()
            log = root / "git.log"
            (shim / "git").write_text(f'#!/bin/sh\necho "$@" >> {shlex.quote(str(log))}\nexec {shlex.quote(real_git)} "$@"\n')
            (shim / "git").chmod(0o755)

            script = (
                f". {shlex.quote(str(dist / 'bash' / 'facet-dusk.sh'))}\n"
                "show() { cd \"$1\" && _facet_dusk_prompt; printf 'L1<%s>\\n' \"$_FACET_DUSK_L1\"; }\n"
                f"show {shlex.quote(str(repo))}\n"
                f"show {shlex.quote(str(deep))}\n"
                f": > {shlex.quote(str(log))}\n"
                f"show {shlex.quote(str(plain))}\n"
                f"[[ -s {shlex.quote(str(log))} ]] || printf 'NOGIT\\n'\n"
                "VIRTUAL_ENV=/opt/envs/tools/.venv\n"
                "sleep 30 &\n"
                f"show {shlex.quote(str(plain))}\n"
                "kill %1\n"
                "unset VIRTUAL_ENV\n"
                f"chmod 555 {shlex.quote(str(locked))}\n"
                f"show {shlex.quote(str(locked))}\n"
            )
            env = {k: v for k, v in os.environ.items() if "FACET_DUSK" not in k and not k.startswith(("GIT_", "SSH_"))}
            env.update(HOME=str(root), LANG="C.UTF-8", TERM="xterm-256color", COLORTERM="truecolor",
                       HISTFILE="/dev/null", PATH=f"{shim}:{env['PATH']}", FACET_DUSK_IDENTITY="0",
                       FACET_DUSK_GLYPHS="square")
            try:
                raw = subprocess.check_output(
                    ["script", "-qec", "bash --noprofile --norc -ic " + shlex.quote(script), "/dev/null"],
                    env=env, timeout=20,
                )
            finally:
                locked.chmod(0o755)
            text = ANSI_ESCAPE_RE.sub(b"", raw).replace(b"\x01", b"").replace(b"\x02", b"").decode("utf-8", "replace")
            lines = [line.strip() for line in re.findall(r"L1<(.*?)>", text)]
            self.assertEqual(len(lines), 5, text)
            at_root, in_deep, in_plain, with_env, in_locked = lines
            # A long arrow leads into the path; segments stand one cell apart. Inside
            # Git the path starts at the repository root; a rebase names the branch it rewrites.
            self.assertEqual(at_root, "┍━━━━━━━━▶  spectra   feature rebase 1/1 !1 ?1 ≡1")
            self.assertTrue(in_deep.startswith("┍━━━━━━━━▶  spectra/…/src/lib/color   feature rebase 1/1"), in_deep)
            self.assertEqual(in_plain, "┍━━━━━━━━▶  ~/notes")
            self.assertIn("NOGIT", text)
            self.assertEqual(with_env, "┍━━━━━━━━▶  ~/notes   py tools  &1")
            if os.geteuid() != 0:
                self.assertEqual(in_locked, "┍━━━━━━━━▶  ~/locked ro")

    def test_prompt_glyph_tiers_share_one_layout(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-tiers-") as tmp:
            root = Path(tmp)
            dist = root / "dist"
            build_all(self.palette, dist)
            (root / "notes").mkdir()
            script = (
                f". {shlex.quote(str(dist / 'bash' / 'facet-dusk.sh'))}\n"
                "cd notes; _facet_dusk_prompt\n"
                "printf 'L1=%s\\nL2=%s\\nPS2=%s\\n' \"$_FACET_DUSK_L1\" \"$_FACET_DUSK_L2\" \"$_FACET_DUSK_PS2\"\n"
                "_FACET_DUSK_T0=1; false; _facet_dusk_prompt; printf 'FAIL=%s\\n' \"$_FACET_DUSK_L2\"\n"
            )
            base = {k: v for k, v in os.environ.items() if "FACET_DUSK" not in k and k != "KONSOLE_VERSION"}
            base.update(HOME=str(root), TERM="xterm-256color", COLORTERM="truecolor", HISTFILE="/dev/null",
                        FACET_DUSK_IDENTITY="0")
            cases = {
                # Konsole draws the legacy-computing wedges itself, so it gets slanted edges.
                "geometric": ({"LANG": "C.UTF-8", "KONSOLE_VERSION": "260803"},
                              "┍━━━━━━━━\uE0B0\U0001FB4B ~/notes \U0001FB5B", "└─\U0001FB4B⟫\U0001FB5B", "   ⟫ "),
                "square": ({"LANG": "C.UTF-8"}, "┍━━━━━━━━▶  ~/notes  ", "└─ ⟫ ", "   ⟫ "),
                "ascii": ({"LANG": "C", "LC_ALL": "C", "KONSOLE_VERSION": "260803"}, "+-------->  ~/notes  ", "+- > ", "   . "),
            }
            for tier, (extra, line1, line2, cont) in cases.items():
                env = dict(base, **extra)
                raw = subprocess.check_output(
                    ["script", "-qec", "bash --noprofile --norc -ic " + shlex.quote(script), "/dev/null"],
                    cwd=str(root), env=env, timeout=20)
                text = ANSI_ESCAPE_RE.sub(b"", raw).replace(b"\x01", b"").replace(b"\x02", b"").decode("utf-8", "replace")
                got = dict(re.findall(r"^(L1|L2|PS2|FAIL)=(.*?)\r?$", text, re.M))
                self.assertEqual(got["L1"], line1, tier)
                self.assertEqual(got["L2"], line2, tier)
                self.assertEqual(got["PS2"], cont, tier)
                # The input mark and continuation marks share column 4. In every tier the context line
                # opens with the same arrow: an eight-cell shaft, a head in column 10, and the path in
                # column 13.
                for line in (got["L1"], got["L2"], got["PS2"]):
                    self.assertEqual(len(line[:3]), 3, tier)
                self.assertEqual(len(set(got["L1"][1:9])), 1, tier)
                self.assertEqual(got["L1"][12:14], "~/", tier)
                self.assertEqual(len(got["L2"]), 5, tier)
                # A failure keeps the shape and switches the input fill from cyan to magenta.
                self.assertEqual(got["FAIL"], line2, tier)
                fills = (bg_truecolor(self.roles["prompt.input_bg"]), bg_truecolor(self.roles["prompt.input_fail_bg"]))
                ok_at, fail_at = (raw.find(f"\x1b[{fill}m".encode()) for fill in fills)
                self.assertGreaterEqual(ok_at, 0, tier)
                self.assertGreater(fail_at, ok_at, tier)

    def test_explicit_bat_theme_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            build_all(self.palette, dist)
            command = '. "$1"; printf "%s" "$JQ_COLORS"'
            for inherited, expected_managed in (
                ({"JQ_COLORS": "0;31"}, False),
                ({"JQ_COLORS": "0;31", "BAT_THEME": "ansi"}, False),
                ({"JQ_COLORS": "0;31", "_FACET_DUSK_MANAGED_BAT_THEME": "FacetDusk"}, True),
            ):
                env = {k: v for k, v in os.environ.items()
                       if k not in ("BAT_THEME", "JQ_COLORS") and "FACET_DUSK" not in k}
                env.update(HOME=tmp, COLORTERM="truecolor", **inherited)
                actual = subprocess.check_output(
                    ["bash", "--noprofile", "--norc", "-ic", command, "test", dist / "bash/facet-dusk.sh"],
                    env=env, stderr=subprocess.DEVNULL, text=True)
                self.assertEqual(actual != "0;31", expected_managed)
            for theme in ("ansi", "FacetDuskPersonal"):
                env = dict(os.environ, HOME=tmp, BAT_THEME=theme, COLORTERM="truecolor")
                env.pop("_FACET_DUSK_MANAGED_BAT_THEME", None)
                env.pop("FACET_DUSK_BAT_THEME", None)
                command = '. "$1"; printf "%s" "$BAT_THEME"'
                actual = subprocess.check_output(
                    ["bash", "--noprofile", "--norc", "-ic", command, "test", dist / "bash/facet-dusk.sh"],
                    env=env, stderr=subprocess.DEVNULL, text=True)
                self.assertEqual(actual, theme)

    def test_tmux_and_fastfetch_and_prompt_safety(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-tmux-") as tmp:
            root = Path(tmp)
            dist = root / "dist"
            build_all(self.palette, dist)

            # tmux truecolor + 256 output check
            conf = dist / "tmux" / "facet-dusk.tmux.conf"
            sock = root / "tmux.sock"
            for mode, expected in (("truecolor", b"38;2;"), ("", b"38;5;")):
                env = dict(os.environ, COLORTERM=mode, TERM="xterm-256color")
                cmd = shlex.join(["tmux", "-S", str(sock), "-f", str(conf), "new-session", "sleep 0.2"])
                raw = subprocess.check_output(["script", "-eqc", cmd, "/dev/null"], env=env, timeout=5)
                self.assertIn(expected, raw)

            # fastfetch config check
            ff = subprocess.check_output(
                ["fastfetch", "--config", str(dist / "fastfetch" / "facet-dusk.jsonc"), "--pipe", "false"]
            )
            self.assertIn(fg_truecolor(self.roles["fastfetch.keys"]).encode(), ff)

            # Force the intermediate usage state independent of this machine's memory usage.
            preset = dist / "fastfetch" / "facet-dusk.jsonc"
            json_text = "\n".join(line for line in preset.read_text().splitlines() if not line.startswith("//"))
            config = json.loads(json_text)
            config["modules"] = [{"type": "memory", "percent": {"green": 0, "yellow": 100}}]
            preset.write_text(json.dumps(config))
            usage = subprocess.check_output(["fastfetch", "--config", str(preset), "--pipe", "false"])
            self.assertIn(fg_truecolor(self.roles["status.warning"]).encode(), usage)

            # prompt path injection & escape neutralization
            evil = root / "x$(touch pwned)y" / "esc\x1b[31mred"
            evil.mkdir(parents=True)
            rc = root / "rc"
            rc.write_text(f". {shlex.quote(str(dist / 'bash' / 'facet-dusk.sh'))}\n")
            out = subprocess.run(
                ["script", "-qec", f"bash --noprofile --rcfile {shlex.quote(str(rc))} -i", "/dev/null"],
                input=b"exit\n",
                cwd=str(evil),
                capture_output=True,
                env={
                    "HOME": str(root),
                    "COLORTERM": "truecolor",
                    "LANG": "C.UTF-8",
                    "TERM": "xterm-256color",
                    "PATH": os.environ["PATH"],
                },
                timeout=10,
            )
            text = out.stdout.decode("utf-8", "replace")
            self.assertFalse((evil / "pwned").exists())
            self.assertIn("x$(touch pwned)y", text)
            self.assertIn("esc?[31mred", text)
            # Semantic marks bracket the prompt, the input, and the command output.
            for mark in (b"\x1b]133;A\x07", b"\x1b]133;B\x07", b"\x1b]133;C\x07"):
                self.assertIn(mark, out.stdout)

    def test_readline_completion_and_multiline(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-rl-") as tmp:
            root = Path(tmp)
            dist = root / "dist"
            build_all(self.palette, dist)
            rc = root / "bashrc"
            rc.write_text(
                f". {shlex.quote(str(dist / 'bash' / 'facet-dusk.sh'))}\n"
                f"bind -f {shlex.quote(str(dist / 'readline' / 'inputrc'))}\n",
                encoding="utf-8",
            )
            (root / "sample-alpha").touch()
            (root / "sample-beta").touch()
            tmux = ["tmux", "-S", str(root / "rl.sock")]
            env = {
                k: v
                for k, v in os.environ.items()
                if "FACET_DUSK" not in k and k not in ("SSH_CONNECTION", "SSH_TTY")
            }
            # The geometric tier runs through tmux and Readline, which must give its wedges one column.
            env.update(HISTFILE="/dev/null", COLORTERM="truecolor", KONSOLE_VERSION="260803")
            # Mirrors _facet_dusk_show_identity: root and containers always show user@host.
            identity_by_default = (
                os.geteuid() == 0 or Path("/run/.containerenv").exists() or Path("/.dockerenv").exists()
            )

            def run(*args: str) -> str:
                return subprocess.check_output(tmux + list(args), text=True, env=env, timeout=5)

            def wait_for(needle: str) -> None:
                for _ in range(40):
                    if needle in run("capture-pane", "-p"):
                        return
                    time.sleep(0.05)
                self.fail(f"Missing {needle!r} in interactive pane")

            cmd = shlex.join(["bash", "--noprofile", "--rcfile", str(rc), "-i"])
            run("-f", "/dev/null", "new-session", "-d", "-c", str(root), cmd)
            try:
                wait_for("└─")
                run("send-keys", "-l", "ls sample-")
                run("send-keys", "Tab", "Tab")
                wait_for("sample-beta")
                run("send-keys", "C-c")
                run("send-keys", "-l", "printf '%s\\n' \\")
                run("send-keys", "Enter")
                run("send-keys", "-l", "'multiline-ok'")
                run("send-keys", "Enter")
                wait_for("multiline-ok")

                def context_rows() -> list[int]:
                    # The context line is the one directly above each `└─` input line.
                    lines = run("capture-pane", "-p").splitlines()
                    return [i - 1 for i, line in enumerate(lines) if line.startswith("└─") and i]

                def prompt_lines() -> list[str]:
                    lines = run("capture-pane", "-p").splitlines()
                    return [lines[i] for i in context_rows()]

                # Local non-root prompts omit user@host. The connector opens the context line with
                # square corners; the input mark and the continuation mark share one column.
                if identity_by_default:
                    self.assertIn("@", prompt_lines()[-1])
                else:
                    self.assertNotIn("@", prompt_lines()[-1])
                lines = run("capture-pane", "-p").splitlines()
                top = context_rows()[-1]
                context, entry = lines[top], lines[top + 1]
                # The context line opens with one long arrow that meets the first segment's edge,
                # well past the input line's two-cell lead.
                self.assertTrue(context.startswith("┍━━━━━━━━\uE0B0\U0001FB4B "), context)
                self.assertTrue(entry.startswith("└─\U0001FB4B⟫\U0001FB5B"), entry)
                cont = next(line for line in lines if line.endswith("'multiline-ok'"))
                self.assertEqual(cont.index("⟫"), entry.index("⟫"))
                for glyph in ("╭", "╰"):
                    self.assertNotIn(glyph, context)
                # A blank line separates output from the next prompt.
                lines = run("capture-pane", "-p").splitlines()
                last_top = context_rows()[-1]
                self.assertEqual(lines[last_top - 1].strip(), "")
                self.assertEqual(lines[last_top - 2].strip(), "multiline-ok")

                run("send-keys", "-l", "(exit 130)")
                run("send-keys", "Enter")
                wait_for("✗ 130 INT")
                # An empty Enter runs nothing, so the stale failure disappears.
                run("send-keys", "Enter")
                for _ in range(40):
                    if len(prompt_lines()) >= 4:
                        break
                    time.sleep(0.05)
                self.assertNotIn("✗", prompt_lines()[-1])

                run("send-keys", "-l", "export SSH_CONNECTION='192.0.2.1 1 192.0.2.2 22'; clear")
                run("send-keys", "Enter")
                for _ in range(40):
                    top = run("capture-pane", "-p").splitlines()[0]
                    if "@" in top:
                        break
                    time.sleep(0.05)
                self.assertIn("@", top)
            finally:
                subprocess.run(tmux + ["kill-server"], capture_output=True)


if __name__ == "__main__":
    unittest.main()
