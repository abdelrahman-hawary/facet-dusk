"""Isolated installer idempotence, uninstall cleanliness, and rollback verification."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from facet_dusk.installer import BLOCK_BEGIN, RUNTIME_REL_PATHS, HostPaths, strip_managed_blocks, audit, install, uninstall
from facet_dusk.palette import Palette


def _snapshot_tree(root: Path) -> dict[str, str]:
    snap: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        rel = str(path.relative_to(root))
        if path.is_symlink():
            snap[rel] = f"symlink:{os.readlink(path)}"
        elif path.is_file():
            snap[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return snap


class InstallerLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.palette = Palette()

    def _make_host(self, root: Path) -> HostPaths:
        cfg = root / ".config"
        data = root / ".local" / "share"
        local_bin = root / ".local" / "bin"
        for d in (cfg / "tmux", data / "konsole", cfg / "bat" / "themes", local_bin):
            d.mkdir(parents=True, exist_ok=True)

        (root / ".bashrc").write_text("# user bashrc\nalias ll='ls -la'\n", encoding="utf-8")
        (root / ".inputrc").write_text("$include /etc/inputrc\nset bell-style none\n", encoding="utf-8")
        (root / ".gitconfig").write_text("[user]\n\tname = Tester\n", encoding="utf-8")
        (cfg / "tmux" / "tmux.conf").write_text("set -g mouse on\n", encoding="utf-8")
        (cfg / "konsolerc").write_text("[Desktop Entry]\nDefaultProfile=User.profile\n", encoding="utf-8")
        (data / "konsole" / "User.profile").write_text(
            "[Appearance]\nFont=JetBrains Mono,15,-1,5,50,0,0,0,0,0\n[General]\nName=User\nTerminalMargin=12\n",
            encoding="utf-8",
        )
        (cfg / "bat").mkdir(exist_ok=True)
        return HostPaths(
            home=root,
            config=cfg,
            data=data,
            local_bin=local_bin,
            target_dir=cfg / "facet-dusk",
            bashrc=root / ".bashrc",
            inputrc=root / ".inputrc",
            gitconfig=root / ".gitconfig",
            tmux_conf=cfg / "tmux" / "tmux.conf",
            konsolerc=cfg / "konsolerc",
            konsole_dir=data / "konsole",
            fastfetch_default=cfg / "fastfetch" / "config.jsonc",
        )

    def test_install_reinstall_idempotent_and_uninstall_clean(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-inst-") as tmp:
            root = Path(tmp)
            hp = self._make_host(root)

            env_patch = {
                "HOME": str(root),
                "XDG_CONFIG_HOME": str(hp.config),
                "XDG_DATA_HOME": str(hp.data),
                "XDG_CACHE_HOME": str(root / ".cache"),
                "BAT_CONFIG_DIR": str(hp.config / "bat"),
                "BAT_CACHE_PATH": str(root / ".cache" / "bat"),
            }
            with mock.patch.dict(os.environ, env_patch):
                install(self.palette, hp, set_default_konsole=True, fastfetch_default=True)
                profile = hp.konsole_dir / "FacetDusk.profile"
                profile.write_text(profile.read_text().replace("Name=Facet Dusk", "Name=Personal"))
                install(self.palette, hp, set_default_konsole=True, fastfetch_default=True)
                snap_first = _snapshot_tree(root)

                # Concurrent retries must converge on the exact same bytes.
                with ThreadPoolExecutor(max_workers=2) as pool:
                    installs = [pool.submit(install, self.palette, hp, set_default_konsole=True,
                                            fastfetch_default=True) for _ in range(2)]
                    for invocation in installs:
                        invocation.result()
                snap_second = _snapshot_tree(root)
                self.assertEqual(snap_first, snap_second)

                # Exactly one managed block per dotfile, user settings intact.
                for rc in (hp.bashrc, hp.inputrc, hp.tmux_conf):
                    self.assertEqual(rc.read_text(encoding="utf-8").count(BLOCK_BEGIN), 1)
                self.assertIn("alias ll='ls -la'", hp.bashrc.read_text(encoding="utf-8"))
                self.assertIn("set -g mouse on", hp.tmux_conf.read_text(encoding="utf-8"))

                prof_text = (hp.konsole_dir / "FacetDusk.profile").read_text(encoding="utf-8")
                self.assertIn("Font=JetBrains Mono,15,-1,5,50,0,0,0,0,0", prof_text)
                self.assertIn("TerminalMargin=12", prof_text)
                self.assertIn(f"ColorScheme={self.palette.slug}", prof_text)

                report = audit(self.palette, hp)
                self.assertTrue(report["runtime_present"])
                self.assertTrue(report["bat_theme_registered"])
                helper = hp.local_bin / "facet-dusk-palette"
                helper.chmod(0o644)
                self.assertFalse(audit(self.palette, hp)["palette_symlink"])
                helper.chmod(0o755)

                deployed = sorted(str(p.relative_to(hp.target_dir)) for p in hp.target_dir.rglob("*") if p.is_file())
                self.assertEqual(deployed, sorted((*RUNTIME_REL_PATHS, "profile.json")))
                self.assertTrue(hp.fastfetch_default.is_symlink())
                self.assertEqual(
                    Path(os.readlink(hp.fastfetch_default)),
                    hp.target_dir / "fastfetch" / "facet-dusk.jsonc",
                )

                note = hp.target_dir / "user-note"
                note.write_text("keep")
                helper = hp.local_bin / "facet-dusk-palette"
                helper.unlink()
                helper.symlink_to(note)
                with self.assertRaisesRegex(ValueError, "another configuration"):
                    install(self.palette, hp)
                uninstall(self.palette, hp)
                self.assertIn("DefaultProfile=User.profile", hp.konsolerc.read_text())
                self.assertIn("Name=Personal", profile.read_text())
                self.assertEqual(note.read_text(), "keep")
                self.assertEqual(list(hp.target_dir.iterdir()), [note])
                self.assertEqual(helper.resolve(), note)
                self.assertFalse(hp.fastfetch_default.exists() or hp.fastfetch_default.is_symlink())
                self.assertNotIn(BLOCK_BEGIN, hp.bashrc.read_text(encoding="utf-8"))
                self.assertNotIn(BLOCK_BEGIN, hp.inputrc.read_text(encoding="utf-8"))
                self.assertNotIn(BLOCK_BEGIN, hp.tmux_conf.read_text(encoding="utf-8"))
                self.assertNotIn("facet-dusk.gitconfig", hp.gitconfig.read_text(encoding="utf-8"))
                self.assertIn("[user]", hp.gitconfig.read_text(encoding="utf-8"))

    def test_uninstall_removes_only_the_files_install_created(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-created-") as tmp:
            root = Path(tmp)
            hp = self._make_host(root)
            for rc in (hp.inputrc, hp.gitconfig, hp.tmux_conf):
                rc.unlink()
            hp.tmux_conf.parent.rmdir()
            with mock.patch.dict(os.environ, self._env(root, hp)):
                install(self.palette, hp)
                for rc in (hp.inputrc, hp.gitconfig, hp.tmux_conf):
                    self.assertTrue(rc.is_file(), rc)
                # A line the owner adds after install keeps that file.
                with hp.tmux_conf.open("a", encoding="utf-8") as conf:
                    conf.write("set -g mouse on\n")
                uninstall(self.palette, hp)
            self.assertFalse(hp.inputrc.exists())
            self.assertFalse(hp.gitconfig.exists())
            self.assertEqual(hp.tmux_conf.read_text(encoding="utf-8").strip(), "set -g mouse on")
            self.assertIn("alias ll='ls -la'", hp.bashrc.read_text(encoding="utf-8"))

    def _env(self, root: Path, hp: HostPaths) -> dict[str, str]:
        return {
            "HOME": str(root),
            "XDG_CONFIG_HOME": str(hp.config),
            "XDG_DATA_HOME": str(hp.data),
            "XDG_CACHE_HOME": str(root / ".cache"),
            "BAT_CONFIG_DIR": str(hp.config / "bat"),
            "BAT_CACHE_PATH": str(root / ".cache" / "bat"),
        }

    def test_jetbrains_theme_selection_round_trip(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-jb-") as tmp:
            root = Path(tmp)
            hp = self._make_host(root)
            ide = hp.config / "JetBrains" / "IntelliJIdea2026.3"
            (ide / "options").mkdir(parents=True)
            (ide / "colors").mkdir()
            (ide / "options" / "colors.scheme.xml").write_text(
                '<application>\n  <component name="EditorColorsManagerImpl">\n'
                '    <global_color_scheme name="_@user_Islands Dark" />\n  </component>\n</application>\n')
            (ide / "options" / "ui.lnf.xml").write_text(
                '<application>\n  <component name="UISettings">\n'
                '    <option name="UI_DENSITY" value="COMPACT" />\n  </component>\n</application>\n')
            # As IntelliJ writes it: two-space indent and no final newline.
            (ide / "options" / "pluginUpdateSources.xml").write_text(
                '<application>\n  <component name="PluginUpdateSources">\n    <sources>\n'
                '      <entry pluginId="Docker">\n'
                '        <updateSource host="https://plugins.jetbrains.com/pluginManager" />\n'
                '      </entry>\n    </sources>\n  </component>\n</application>')
            (ide / "colors" / "_@user_Islands Dark.icls").write_text(
                '<scheme name="_@user_Islands Dark" version="142" parent_scheme="Darcula">\n'
                '  <option name="EDITOR_FONT_NAME" value="JetBrains Mono" />\n'
                '  <option name="LINE_SPACING" value="1.2" />\n</scheme>\n')
            plugins = hp.data / "JetBrains" / ide.name
            (plugins / "SomePlugin" / "lib").mkdir(parents=True)
            (plugins / "SomePlugin" / "lib" / "some.jar").write_text("keep")
            before = _snapshot_tree(root)

            with mock.patch.dict(os.environ, self._env(root, hp)):
                install(self.palette, hp, with_jetbrains=True)
                snap = _snapshot_tree(root)
                install(self.palette, hp, with_jetbrains=True)
                self.assertEqual(_snapshot_tree(root), snap, "reinstall must not change anything")

                report = audit(self.palette, hp)
                for key in ("jetbrains_plugin", "jetbrains_selected", "jetbrains_scheme_current",
                            "jetbrains_update_source", "idea_colors_current"):
                    self.assertTrue(report[key], key)
                # The plugin's update source is the local repository, never Marketplace, and the
                # repository lists the installed jar. Other plugins keep their sources.
                sources = (ide / "options" / "pluginUpdateSources.xml").read_text()
                repository = hp.target_dir / "jetbrains" / "updatePlugins.xml"
                self.assertIn(f'<entry pluginId="facet-dusk.theme">\n        <updateSource host="{repository.as_uri()}" />', sources)
                self.assertIn('<entry pluginId="Docker">', sources)
                self.assertIn(f'url="{(plugins / "facet-dusk-theme.jar").as_uri()}"', repository.read_text())
                scheme = (ide / "colors" / "_@user_Facet Dusk.icls").read_text()
                self.assertIn('name="EDITOR_FONT_NAME" value="JetBrains Mono"', scheme)
                self.assertIn('name="LINE_SPACING" value="1.2"', scheme)
                self.assertIn('themeId="FacetDusk"', (ide / "options" / "laf.xml").read_text())
                self.assertTrue((plugins / "facet-dusk-theme.jar").is_file())

                # Saving settings in IntelliJ rewrites two owned files in equivalent forms: the
                # update source in its $USER_HOME$ macro form, and the scheme as a partial save
                # that keeps only what differs from the bundled Facet Dusk scheme. Neither is drift,
                # and uninstall must still recognise the source as its own.
                user_sources = ide / "options" / "pluginUpdateSources.xml"
                macro = "file://$USER_HOME$/" + repository.relative_to(hp.home).as_posix()
                user_sources.write_text(user_sources.read_text().replace(repository.as_uri(), macro))
                (ide / "colors" / "_@user_Facet Dusk.icls").write_text(
                    '<scheme name="_@user_Facet Dusk" version="142" parent_scheme="Darcula">\n'
                    '  <option name="FONT_SCALE" value="1.0" />\n  <metaInfo>\n'
                    '    <property name="ide">idea</property>\n'
                    '    <property name="originalScheme">Facet Dusk</property>\n'
                    '    <property name="partialSave">true</property>\n  </metaInfo>\n'
                    '  <option name="LINE_SPACING" value="1.2" />\n'
                    '  <option name="EDITOR_FONT_NAME" value="JetBrains Mono" />\n</scheme>')
                report = audit(self.palette, hp)
                for key in ("jetbrains_scheme_current", "jetbrains_update_source", "idea_colors_current"):
                    self.assertTrue(report[key], key)
                # A partial save that overrides a palette color is real drift.
                partial = (ide / "colors" / "_@user_Facet Dusk.icls").read_text()
                (ide / "colors" / "_@user_Facet Dusk.icls").write_text(partial.replace(
                    "</scheme>", '  <colors>\n    <option name="CARET_COLOR" value="123456" />\n'
                    '  </colors>\n</scheme>'))
                self.assertFalse(audit(self.palette, hp)["jetbrains_scheme_current"])
                (ide / "colors" / "_@user_Facet Dusk.icls").write_text(partial)
                # Reinstalling leaves the equivalent forms alone, so Backup and Sync sees no change.
                normalized = _snapshot_tree(root)
                install(self.palette, hp, with_jetbrains=True)
                self.assertEqual(_snapshot_tree(root), normalized)

                uninstall(self.palette, hp)
            after = _snapshot_tree(root)
            for rel, digest in before.items():
                if rel.startswith(".config/JetBrains") or rel.startswith(".local/share/JetBrains"):
                    self.assertEqual(after.get(rel), digest, f"{rel} was not restored")
            self.assertFalse((ide / "options" / "laf.xml").exists())
            self.assertFalse((plugins / "facet-dusk-theme.jar").exists())
            self.assertFalse((ide / "colors" / "_@user_Facet Dusk.icls").exists())
            self.assertFalse((hp.target_dir / "jetbrains").exists())

    def test_live_mode_permits_only_konsole_color_updates(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-live-") as tmp:
            root = Path(tmp)
            hp = self._make_host(root)
            with mock.patch.dict(os.environ, self._env(root, hp)), \
                 mock.patch("facet_dusk.installer._is_real_user_home", return_value=True), \
                 mock.patch("facet_dusk.installer._running_process_names", return_value={"konsole"}):
                before = _snapshot_tree(root)
                with self.assertRaisesRegex(RuntimeError, "--live"):
                    install(self.palette, hp)
                with self.assertRaisesRegex(RuntimeError, "konsolerc"):
                    install(self.palette, hp, live=True, set_default_konsole=True)
                self.assertEqual(_snapshot_tree(root), before)
                install(self.palette, hp, live=True)
                self.assertTrue(audit(self.palette, hp)["konsole_profile"])
                self.assertIn("DefaultProfile=User.profile", hp.konsolerc.read_text())
            with mock.patch("facet_dusk.installer._is_real_user_home", return_value=True), \
                 mock.patch("facet_dusk.installer._running_process_names", return_value={"intellij-idea"}):
                with self.assertRaisesRegex(RuntimeError, "IntelliJ"):
                    install(self.palette, hp, live=True, with_jetbrains=True)

    def test_foreign_theme_symlink_refused_before_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hp = self._make_host(root)
            custom = root / "custom-theme"
            custom.write_text("keep")
            (hp.config / "bat/themes/FacetDusk.tmTheme").symlink_to(custom)
            with mock.patch.dict(os.environ, {"HOME": tmp, "BAT_CONFIG_DIR": str(hp.config / "bat"),
                                              "BAT_CACHE_PATH": str(root / "bat-cache")}):
                before = _snapshot_tree(root)
                with self.assertRaisesRegex(ValueError, "symlink"):
                    install(self.palette, hp)
                self.assertEqual(_snapshot_tree(root), before)

    def test_unterminated_block_fails_closed(self):
        with self.assertRaises(ValueError):
            strip_managed_blocks(f"{BLOCK_BEGIN}\nuser_setting=keep\n")

    def test_rollback_guard_on_mid_install_failure(self) -> None:
        with tempfile.TemporaryDirectory(prefix="facet-dusk-rollback-") as tmp:
            root = Path(tmp)
            hp = self._make_host(root)
            before = _snapshot_tree(root)
            env_patch = {
                "HOME": str(root),
                "XDG_CONFIG_HOME": str(hp.config),
                "XDG_DATA_HOME": str(hp.data),
                "XDG_CACHE_HOME": str(root / ".cache"),
                "BAT_CONFIG_DIR": str(hp.config / "bat"),
                "BAT_CACHE_PATH": str(root / ".cache" / "bat"),
            }
            with mock.patch.dict(os.environ, env_patch):
                with mock.patch("facet_dusk.installer.os.symlink", side_effect=OSError("simulated failure")):
                    with self.assertRaises(OSError):
                        install(self.palette, hp, set_default_konsole=True)
            after = _snapshot_tree(root)
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
