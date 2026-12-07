"""Command-line entrypoint for building, documenting, auditing, and installing Facet Dusk."""

from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from facet_dusk.installer import HostPaths, audit, install, uninstall
from facet_dusk.palette import DEFAULT_PALETTE_PATH, Palette, REPO_ROOT
from facet_dusk.release import finalize
from facet_dusk.targets import build_all, render_palette_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="facet-dusk", description="Facet Dusk build and workstation manager")
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH, help="Path to palette JSON SSOT")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("version", help="Show the most recent official release for this revision")
    sub.add_parser("release", help="Verify the deployed revision and record its official local tag")

    p_build = sub.add_parser("build", help="Generate all theme targets from palette SSOT")
    p_build.add_argument("--out", type=Path, default=REPO_ROOT / "build", help="Output directory")

    p_docs = sub.add_parser("docs", help="Regenerate docs/PALETTE.md from palette SSOT")
    p_docs.add_argument("--out", type=Path, default=REPO_ROOT / "docs" / "PALETTE.md")

    sub.add_parser("audit", help="Read-only workstation integration report")

    p_inst = sub.add_parser("install", help="Install or idempotently update workstation integrations")
    p_inst.add_argument("--dry-run", action="store_true")
    p_inst.add_argument("--set-default-konsole", action="store_true")
    p_inst.add_argument("--fastfetch-default", action="store_true")
    p_inst.add_argument("--with-jetbrains", action="store_true")
    p_inst.add_argument("--idea-scheme", type=Path)
    p_inst.add_argument("--zed-theme", type=Path)
    p_inst.add_argument("--live", action="store_true",
                        help="Update Konsole colors while Konsole runs; open windows keep their loaded colors")

    p_un = sub.add_parser("uninstall", help="Remove Facet Dusk integrations cleanly")
    p_un.add_argument("--dry-run", action="store_true")

    sub.add_parser("verify", help="Run the full automated verification suite")

    args = parser.parse_args(argv)
    palette = Palette(args.palette)

    if args.command == "version":
        print(f"{palette.name} {palette.version} · Build {palette.build}")
        return 0

    if args.command == "build":
        written = build_all(palette, args.out)
        print(f"Built {len(written)} files into {args.out}")
        return 0

    if args.command == "docs":
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(render_palette_markdown(palette), encoding="utf-8")
        print(f"Wrote {args.out}")
        return 0

    if args.command == "audit":
        report = audit(palette, HostPaths.from_env())
        print(json.dumps(report, indent=2))
        return 0

    if args.command == "install":
        actions = install(
            palette,
            set_default_konsole=args.set_default_konsole,
            fastfetch_default=args.fastfetch_default,
            with_jetbrains=args.with_jetbrains,
            idea_scheme_path=args.idea_scheme,
            zed_theme_path=args.zed_theme,
            live=args.live,
            dry_run=args.dry_run,
        )
        for item in actions:
            print(" -", item)
        return 0

    if args.command == "uninstall":
        actions = uninstall(palette, dry_run=args.dry_run)
        for item in actions:
            print(" -", item)
        return 0

    if args.command in ("verify", "release"):
        if args.command == "release":
            head = subprocess.check_output(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], text=True).strip()
        with tempfile.TemporaryDirectory(prefix="facet-dusk-verify-") as home:
            env = {"HOME": home, "PATH": os.environ["PATH"], "TERM": "xterm-256color",
                   "LANG": "C.UTF-8", "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run(["git", "config", "--global", "--add", "safe.directory", str(REPO_ROOT)],
                           env=env, check=True)
            result = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                                     "-v", "-s", "tests"], cwd=REPO_ROOT, env=env)
        if result.returncode:
            return result.returncode
        if args.command == "release":
            if args.palette.resolve() != DEFAULT_PALETTE_PATH.resolve():
                parser.error("An official release requires the project palette.")
            report = audit(palette, HostPaths.from_env())
            required = ("runtime_present", "bash_block", "inputrc_block", "tmux_block",
                        "git_include", "konsole_profile", "palette_symlink")
            # An installed JetBrains integration must be current too; an absent one is fine.
            stale_ide = any(report[k] is False for k in (
                "jetbrains_scheme_current", "jetbrains_update_source", "idea_colors_current")) or (
                report["jetbrains_selected"] and not report["jetbrains_plugin"])
            if (report["drift"] or report["bat_theme_registered"] is False or stale_ide
                    or not all(report[k] for k in required)):
                parser.error("Installed integration checks failed. Inspect the audit report.")
            try:
                release = finalize(REPO_ROOT, date.today(), expected_head=head)
            except ValueError as exc:
                parser.error(str(exc))
            print(f"Released {release.version} · Build {release.build}")
        return 0

    return 2
