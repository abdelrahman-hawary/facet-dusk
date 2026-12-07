"""Idempotent, transactional installer and uninstaller for Facet Dusk."""

from __future__ import annotations

import configparser
from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import hashlib
import json
import shlex
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from facet_dusk.config import (BLOCK_BEGIN, RollbackGuard, apply_managed_block, ini_get,
                               ini_set, ini_unset, strip_managed_blocks)
from facet_dusk import jetbrains
from facet_dusk.palette import Palette
from facet_dusk.targets import HEADER, build_all, build_konsole_profile_overrides, update_idea_icls

RUNTIME_REL_PATHS: tuple[str, ...] = (
    "bash/facet-dusk.sh",
    "bash/colors.sh",
    "bash/palette.tsv",
    "bin/facet-dusk-palette",
    "fastfetch/facet-dusk.jsonc",
    "git/facet-dusk.gitconfig",
    "readline/inputrc",
    "ripgrep/truecolor.rc",
    "ripgrep/256.rc",
    "tmux/facet-dusk.tmux.conf",
)


@dataclass(frozen=True)
class HostPaths:
    home: Path
    config: Path
    data: Path
    local_bin: Path
    target_dir: Path
    bashrc: Path
    inputrc: Path
    gitconfig: Path
    tmux_conf: Path
    konsolerc: Path
    konsole_dir: Path
    fastfetch_default: Path

    @classmethod
    def from_env(cls) -> "HostPaths":
        home = Path(os.environ.get("HOME", Path.home()))
        cfg = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config"))
        data = Path(os.environ.get("XDG_DATA_HOME", home / ".local" / "share"))
        xdg_tmux = cfg / "tmux" / "tmux.conf"
        legacy_tmux = home / ".tmux.conf"
        tmux_conf = xdg_tmux if xdg_tmux.exists() or not legacy_tmux.exists() else legacy_tmux
        return cls(
            home=home,
            config=cfg,
            data=data,
            local_bin=home / ".local" / "bin",
            target_dir=cfg / "facet-dusk",
            bashrc=home / ".bashrc",
            inputrc=home / ".inputrc",
            gitconfig=home / ".gitconfig",
            tmux_conf=tmux_conf,
            konsolerc=cfg / "konsolerc",
            konsole_dir=data / "konsole",
            fastfetch_default=cfg / "fastfetch" / "config.jsonc",
        )


def _bat_binary() -> str | None:
    return shutil.which("bat") or shutil.which("batcat")


def _bat_config_dir(bat_exe: str) -> Path:
    env = {k: v for k, v in os.environ.items()}
    return Path(
        subprocess.check_output([bat_exe, "--config-dir"], text=True, env=env).strip()
    )


def _bat_cache_dir(bat_exe: str) -> Path:
    env = {k: v for k, v in os.environ.items()}
    return Path(
        subprocess.check_output([bat_exe, "--cache-dir"], text=True, env=env).strip()
    )


def _running_process_names() -> set[str]:
    names: set[str] = set()
    uid = os.getuid()
    proc = Path("/proc")
    if not proc.exists():
        return names
    for entry in proc.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            if entry.stat().st_uid != uid:
                continue
            comm = (entry / "comm").read_text(encoding="utf-8", errors="ignore").strip()
            cmdline = ""
            if "java" in comm:
                cmdline = (entry / "cmdline").read_bytes().replace(b"\x00", b" ").decode("utf-8", "ignore")
        except OSError:
            continue
        names.add(comm)
        if comm in ("idea", "idea.sh") or ("java" in comm and "com.intellij.idea.Main" in cmdline):
            names.add("intellij-idea")
    return names


def _is_real_user_home(home: Path) -> bool:
    import pwd
    try:
        real_home = Path(pwd.getpwuid(os.getuid()).pw_dir).resolve()
        return home.resolve() == real_home
    except KeyError:
        return False


@dataclass(frozen=True)
class JetBrainsPaths:
    config: Path
    plugins: Path
    repository: Path  # the local plugin repository named as the theme plugin's update source
    home: Path  # what IntelliJ's $USER_HOME$ macro stands for

    def names_repository(self, source: str | None) -> bool:
        """Whether an update source names our repository, in the absolute form the installer
        writes or in the $USER_HOME$ macro form IntelliJ rewrites it to when saving."""
        macro = "file://$USER_HOME$/"
        if source and source.startswith(macro):
            source = (self.home / source[len(macro):]).as_uri()
        return source == self.repository.as_uri()

    @property
    def jar(self) -> Path:
        return self.plugins / jetbrains.PLUGIN_JAR

    @property
    def laf(self) -> Path:
        return self.config / "options" / "laf.xml"

    @property
    def scheme_selection(self) -> Path:
        return self.config / "options" / "colors.scheme.xml"

    @property
    def update_sources(self) -> Path:
        return self.config / "options" / "pluginUpdateSources.xml"

    def scheme_file(self, name: str) -> Path:
        return self.config / "colors" / f"{name}.icls"


def discover_jetbrains(paths: HostPaths) -> JetBrainsPaths | None:
    """Newest IntelliJ IDEA configuration and its plugin directory, if the IDE has been run."""
    configs = sorted((paths.config / "JetBrains").glob("IntelliJIdea*"), reverse=True)
    configs = [cfg for cfg in configs if (cfg / "options").is_dir()]
    if not configs:
        return None
    return JetBrainsPaths(
        configs[0],
        paths.data / "JetBrains" / configs[0].name,
        paths.target_dir / "jetbrains" / jetbrains.UPDATE_REPOSITORY,
        paths.home,
    )


def _read(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.is_file() else None


def _owned_plugin_jar(path: Path) -> bool:
    import zipfile
    try:
        with zipfile.ZipFile(path) as jar:
            return f"<id>{jetbrains.PLUGIN_ID}</id>" in jar.read("META-INF/plugin.xml").decode("utf-8")
    except (OSError, KeyError, zipfile.BadZipFile):
        return False


def discover_idea_scheme(paths: HostPaths) -> Path | None:
    """Locate the active JetBrains IntelliJ IDEA global color scheme `.icls` file."""
    jb_root = paths.config / "JetBrains"
    if not jb_root.is_dir():
        return None
    candidates = sorted(jb_root.glob("IntelliJIdea*"), reverse=True)
    for cfg_dir in candidates:
        scheme_xml = cfg_dir / "options" / "colors.scheme.xml"
        if not scheme_xml.is_file():
            continue
        try:
            tree = ET.fromstring(scheme_xml.read_text(encoding="utf-8"))
        except ET.ParseError:
            continue
        node = tree.find(".//global_color_scheme")
        if node is None:
            continue
        scheme_name = node.get("name", "")
        if not scheme_name or Path(scheme_name).name != scheme_name:
            continue
        icls_path = cfg_dir / "colors" / f"{scheme_name}.icls"
        if icls_path.is_file():
            return icls_path
    return None


def _write_text_preserve_mode(path: Path, text: str, default_mode: int = 0o644) -> None:
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = os.stat(path).st_mode & 0o777 if path.exists() else default_mode
    path.write_text(text, encoding="utf-8")
    path.chmod(mode)


@contextmanager
def _transaction(hp: HostPaths):
    """Serialize install and removal for this account without leaving a lock file."""
    fd = os.open(hp.home, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        with RollbackGuard() as guard:
            yield guard
    finally:
        os.close(fd)


def _runtime_files(hp: HostPaths):
    root = hp.target_dir
    for rel in RUNTIME_REL_PATHS:
        dest = root / rel
        if root.is_symlink() or dest.parent.is_symlink() or dest.is_symlink():
            raise ValueError(f"Unexpected symlink in runtime path: {dest}")
        yield dest


def _profile_keys(palette: Palette):
    overrides = configparser.ConfigParser(interpolation=None)
    overrides.optionxform = str
    overrides.read_string(build_konsole_profile_overrides(palette))
    for group in overrides.sections():
        for key, value in overrides[group].items():
            yield group, key, value


def _check_generated_asset(path: Path) -> None:
    if path.is_symlink():
        raise ValueError(f"Unexpected symlink in managed theme: {path}")
    if path.is_file():
        with path.open("rb") as stream:
            if HEADER.encode() not in stream.read(512):
                raise ValueError(f"Existing theme belongs to another configuration: {path}")


# A new ~/.inputrc starts by including the system file, so Readline keeps its distribution defaults.
INPUTRC_SEED = "$include /etc/inputrc\n"


def _profile_receipt(hp: HostPaths) -> tuple[Path, dict]:
    path = hp.target_dir / "profile.json"
    if path.is_symlink() or hp.target_dir.is_symlink():
        raise ValueError(f"Unexpected symlink at {path}")
    return path, json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _owned_link(path: Path, target: Path) -> bool:
    return path.is_symlink() and path.resolve() == target.resolve()


def _check_link(path: Path, target: Path) -> None:
    if (path.exists() or path.is_symlink()) and not _owned_link(path, target):
        raise ValueError(f"Existing file belongs to another configuration: {path}")


def _hooks(hp: HostPaths) -> dict[Path, str]:
    script = shlex.quote(str(hp.target_dir / "bash/facet-dusk.sh"))
    return {
        hp.bashrc: f"[ -f {script} ] && . {script}",
        hp.inputrc: f"$include {hp.target_dir / 'readline/inputrc'}",
        hp.tmux_conf: "source-file -q " + shlex.quote(str(hp.target_dir / "tmux/facet-dusk.tmux.conf")),
    }


def install(
    palette: Palette,
    paths: HostPaths | None = None,
    *,
    set_default_konsole: bool = False,
    fastfetch_default: bool = False,
    with_jetbrains: bool = False,
    idea_scheme_path: Path | None = None,
    zed_theme_path: Path | None = None,
    live: bool = False,
    dry_run: bool = False,
) -> list[str]:
    """Install or idempotently update Facet Dusk on the target `HostPaths`.

    `live` permits updating Konsole's colorscheme and profile color keys while Konsole runs.
    Running windows keep their loaded colors; new Konsole instances read the update.
    """
    hp = paths or HostPaths.from_env()
    actions: list[str] = []

    if not dry_run and _is_real_user_home(hp.home):
        running = _running_process_names()
        if (with_jetbrains or idea_scheme_path) and "intellij-idea" in running:
            raise RuntimeError("IntelliJ IDEA is currently running; close it before changing its theme or schemes.")
        if "konsole" in running and not live:
            raise RuntimeError("Konsole is running. Close it, or pass --live to update its colors in place.")
        if "konsole" in running and set_default_konsole:
            raise RuntimeError("Konsole rewrites konsolerc while running; set the default profile with Konsole closed.")

    with tempfile.TemporaryDirectory(prefix="facet-dusk-stage-") as stage_raw:
        stage = Path(stage_raw) / "runtime"
        build_all(palette, stage)

        bat_exe = _bat_binary()
        bat_themes_dir = _bat_config_dir(bat_exe) / "themes" if bat_exe else None
        bat_cache_dir = _bat_cache_dir(bat_exe) if bat_exe else None
        resolved_idea = idea_scheme_path
        jb = discover_jetbrains(hp) if with_jetbrains else None
        if with_jetbrains and jb is None:
            raise ValueError("No IntelliJ IDEA configuration found. Start the IDE once, then install again.")

        if dry_run:
            actions.append(f"[dry-run] stage and deploy theme runtime to {hp.target_dir}")
            actions.append(f"[dry-run] update managed block in {hp.bashrc}")
            actions.append(f"[dry-run] update managed block in {hp.inputrc}")
            actions.append(f"[dry-run] update managed block in {hp.tmux_conf}")
            actions.append(f"[dry-run] ensure git include.path in {hp.gitconfig}")
            actions.append(f"[dry-run] install Konsole scheme & profile under {hp.konsole_dir}")
            if bat_themes_dir:
                actions.append(f"[dry-run] install bat theme {palette.slug}.tmTheme and rebuild cache")
            if fastfetch_default:
                actions.append(f"[dry-run] install fastfetch preset to {hp.fastfetch_default}")
            if jb:
                actions.append(f"[dry-run] install the {palette.name} IntelliJ theme plugin into {jb.plugins}"
                               f" and name {jb.repository} as its update source")
                actions.append(f"[dry-run] select the {palette.name} UI theme and editor scheme in {jb.config}")
            if resolved_idea:
                actions.append(f"[dry-run] update JetBrains console/terminal keys in {resolved_idea}")
            if zed_theme_path:
                actions.append(f"[dry-run] write Zed theme to {zed_theme_path}")
            return actions

        with _transaction(hp) as guard:
            _check_link(hp.local_bin / "facet-dusk-palette", hp.target_dir / "bin/facet-dusk-palette")
            if fastfetch_default:
                _check_link(hp.fastfetch_default, hp.target_dir / "fastfetch/facet-dusk.jsonc")
            receipt_path, receipt = _profile_receipt(hp)
            guard.capture(receipt_path)
            assets = [hp.konsole_dir / f"{palette.slug}.colorscheme"]
            if (hp.konsole_dir / "FacetDusk.profile").is_symlink():
                raise ValueError("Cannot update a symlinked Konsole profile.")
            if bat_themes_dir:
                assets.append(bat_themes_dir / f"{palette.slug}.tmTheme")
            for asset in assets:
                _check_generated_asset(asset)
            # Snapshot every path that will be written or mutated.
            for p in (
                *_runtime_files(hp),
                hp.bashrc,
                hp.inputrc,
                hp.tmux_conf,
                hp.gitconfig,
                hp.local_bin / "facet-dusk-palette",
                hp.konsole_dir / f"{palette.slug}.colorscheme",
                hp.konsole_dir / "FacetDusk.profile",
                hp.konsolerc,
            ):
                guard.capture(p)
                if p.is_symlink() and p != hp.local_bin / "facet-dusk-palette":
                    guard.capture(p.resolve())
            if fastfetch_default:
                guard.capture(hp.fastfetch_default)
            if bat_themes_dir and bat_cache_dir:
                guard.capture(bat_themes_dir / f"{palette.slug}.tmTheme")
                for cache_file in ("themes.bin", "syntaxes.bin", "metadata.yaml"):
                    guard.capture(bat_cache_dir / cache_file)
            if resolved_idea:
                guard.capture(resolved_idea.resolve())
            if jb:
                user_scheme = jb.scheme_file(jetbrains.user_scheme_name(palette))
                for p in (jb.jar, jb.laf, jb.scheme_selection, jb.update_sources, jb.repository, user_scheme):
                    if p.is_symlink():
                        raise ValueError(f"Unexpected symlink in IntelliJ configuration: {p}")
                    guard.capture(p)
                if jb.jar.exists() and not _owned_plugin_jar(jb.jar):
                    raise ValueError(f"Existing plugin belongs to another configuration: {jb.jar}")
            if zed_theme_path:
                guard.capture(zed_theme_path.resolve())

            # Only replace the files this installation owns.
            hp.target_dir.parent.mkdir(parents=True, exist_ok=True)
            for rel in RUNTIME_REL_PATHS:
                src_file = stage / rel
                dst_file = hp.target_dir / rel
                dst_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src_file, dst_file)
            (hp.target_dir / "bin" / "facet-dusk-palette").chmod(0o755)
            actions.append(f"deployed {len(RUNTIME_REL_PATHS)} runtime files to {hp.target_dir}")

            # Uninstall removes the files and folders recorded here once only their seed remains.
            created = receipt.setdefault("created", [])
            def note_created(path: Path) -> None:
                created.extend(str(p) for p in (path.parent, path) if not p.exists() and str(p) not in created)
            for path, body in _hooks(hp).items():
                note_created(path)
                before = path.read_text(encoding="utf-8") if path.exists() else ""
                if path == hp.inputrc and not path.exists() and Path("/etc/inputrc").is_file():
                    before = INPUTRC_SEED
                _write_text_preserve_mode(path, apply_managed_block(before, body))
                actions.append(f"updated managed block in {path}")

            # Git include.path
            git_include = str(hp.target_dir / "git" / "facet-dusk.gitconfig")
            existing_includes: list[str] = []
            if hp.gitconfig.exists():
                proc = subprocess.run(
                    ["git", "config", "--file", str(hp.gitconfig), "--get-all", "include.path"],
                    capture_output=True,
                    text=True,
                )
                if proc.returncode in (0, 1):
                    existing_includes = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
            if existing_includes.count(git_include) > 1:
                subprocess.run(
                    ["git", "config", "--file", str(hp.gitconfig), "--fixed-value", "--unset-all", "include.path", git_include],
                    check=True,
                )
                existing_includes = []
            if git_include not in existing_includes:
                note_created(hp.gitconfig)
                hp.gitconfig.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(
                    ["git", "config", "--file", str(hp.gitconfig), "--add", "include.path", git_include],
                    check=True,
                )
            actions.append(f"configured git include.path in {hp.gitconfig}")

            # bat
            if bat_exe and bat_themes_dir:
                bat_themes_dir.mkdir(parents=True, exist_ok=True)
                theme_src = stage / "bat" / f"{palette.slug}.tmTheme"
                theme_dst = bat_themes_dir / f"{palette.slug}.tmTheme"
                src_bytes = theme_src.read_bytes()
                dst_bytes = theme_dst.read_bytes() if theme_dst.is_file() else None
                cache_missing = not (bat_cache_dir and (bat_cache_dir / "themes.bin").is_file())
                if src_bytes != dst_bytes or cache_missing:
                    shutil.copyfile(theme_src, theme_dst)
                    env = {k: v for k, v in os.environ.items() if k not in ("BAT_THEME", "BAT_OPTS")}
                    env["BAT_CONFIG_DIR"] = str(bat_themes_dir.parent)
                    if bat_cache_dir:
                        env["BAT_CACHE_PATH"] = str(bat_cache_dir)
                    subprocess.run([bat_exe, "cache", "--build"], check=True, cwd="/", env=env, capture_output=True)
                    actions.append(f"installed bat theme {palette.slug}.tmTheme and rebuilt cache")
                else:
                    actions.append(f"bat theme {palette.slug}.tmTheme already current")

            # Konsole colorscheme and non-destructive profile merge
            hp.konsole_dir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(
                stage / "konsole" / f"{palette.slug}.colorscheme",
                hp.konsole_dir / f"{palette.slug}.colorscheme",
            )
            profile_path = hp.konsole_dir / "FacetDusk.profile"
            if profile_path.exists():
                prof_text = profile_path.read_text(encoding="utf-8")
                created = receipt.get("generated_profile") == hashlib.sha256(profile_path.read_bytes()).hexdigest()
            else:
                created = True
                dflt = ini_get(hp.konsolerc.read_text(encoding="utf-8"), "Desktop Entry", "DefaultProfile") if hp.konsolerc.exists() else None
                src_prof = hp.konsole_dir / dflt if dflt and Path(dflt).name == dflt else None
                if src_prof and src_prof.is_file():
                    prof_text = src_prof.read_text(encoding="utf-8")
                else:
                    prof_text = "[General]\nParent=FALLBACK/\n"
                prof_text = ini_set(prof_text, "General", "Name", palette.name)
            original = receipt.setdefault("original_colors", {})
            for group, key, value in _profile_keys(palette):
                group_values = original.setdefault(group, {})
                group_values.setdefault(key, ini_get(prof_text, group, key))
                prof_text = ini_set(prof_text, group, key, value)
            _write_text_preserve_mode(profile_path, prof_text)
            receipt["generated_profile"] = hashlib.sha256(profile_path.read_bytes()).hexdigest() if created else None
            if set_default_konsole:
                krc_orig = hp.konsolerc.read_text(encoding="utf-8") if hp.konsolerc.exists() else ""
                previous = ini_get(krc_orig, "Desktop Entry", "DefaultProfile")
                if previous != profile_path.name:
                    receipt["previous_default"] = previous
                _write_text_preserve_mode(hp.konsolerc, ini_set(krc_orig, "Desktop Entry", "DefaultProfile", "FacetDusk.profile"), 0o600)
            _write_text_preserve_mode(receipt_path, json.dumps(receipt, sort_keys=True) + "\n", 0o600)
            actions.append(f"installed Konsole scheme {palette.slug}.colorscheme and updated FacetDusk.profile")

            # fastfetch (symlink default config to runtime preset to avoid duplicate file)
            if fastfetch_default:
                hp.fastfetch_default.parent.mkdir(parents=True, exist_ok=True)
                if hp.fastfetch_default.is_symlink() or hp.fastfetch_default.exists():
                    hp.fastfetch_default.unlink()
                os.symlink(hp.target_dir / "fastfetch" / "facet-dusk.jsonc", hp.fastfetch_default)
                actions.append(f"linked {hp.fastfetch_default}")

            # Helper binary symlink
            hp.local_bin.mkdir(parents=True, exist_ok=True)
            link_path = hp.local_bin / "facet-dusk-palette"
            if link_path.is_symlink() or link_path.exists():
                link_path.unlink()
            os.symlink(hp.target_dir / "bin" / "facet-dusk-palette", link_path)
            actions.append(f"linked {link_path}")

            # Optional IDE integrations
            if jb:
                actions += _install_jetbrains(palette, jb, receipt)
                _write_text_preserve_mode(receipt_path, json.dumps(receipt, sort_keys=True) + "\n", 0o600)
            if resolved_idea:
                before_xml = resolved_idea.read_text(encoding="utf-8")
                after_xml = update_idea_icls(before_xml, palette)
                _write_text_preserve_mode(resolved_idea, after_xml)
                actions.append(f"updated IntelliJ scheme {resolved_idea}")
            if zed_theme_path:
                _write_text_preserve_mode(
                    zed_theme_path,
                    (stage / "zed" / "facet-dusk.json").read_text(encoding="utf-8"),
                )
                actions.append(f"updated Zed theme {zed_theme_path}")

    return actions


def _install_jetbrains(palette: Palette, jb: JetBrainsPaths, receipt: dict) -> list[str]:
    """Install the theme plugin and select its UI theme and editable editor scheme."""
    actions: list[str] = []
    jar = jetbrains.build_plugin_jar(palette)
    if not jb.jar.is_file() or jb.jar.read_bytes() != jar:
        jb.plugins.mkdir(parents=True, exist_ok=True)
        jb.jar.write_bytes(jar)
        jb.jar.chmod(0o644)
    actions.append(f"installed IntelliJ theme plugin {jb.jar}")

    name = jetbrains.user_scheme_name(palette)
    user_scheme = jb.scheme_file(name)
    laf_text, selection_text = _read(jb.laf), _read(jb.scheme_selection)
    previous = jetbrains.selected("scheme", selection_text)
    state = receipt.setdefault("jetbrains", {})
    if jetbrains.selected("laf", laf_text) != jetbrains.THEME_ID:
        state["previous_laf"] = laf_text
    if previous != name:
        state["previous_scheme"] = previous
    if "created_scheme" not in state:
        state["created_scheme"] = not user_scheme.exists()

    # Keep the fonts of our scheme, or of the scheme it replaces, when regenerating it.
    carry = _read(user_scheme)
    if carry is None and previous and Path(previous).name == previous:
        carry = _read(jb.scheme_file(previous))
    user_scheme.parent.mkdir(parents=True, exist_ok=True)
    # A scheme the IDE has re-saved in an equivalent form stays as it is, so a reinstall gives
    # Backup and Sync nothing to upload.
    if not (user_scheme.is_file() and _user_scheme_current(palette, carry)):
        _write_text_preserve_mode(user_scheme, jetbrains.build_user_scheme(palette, carry))
    _write_text_preserve_mode(jb.laf, jetbrains.select("laf", jetbrains.THEME_ID, laf_text))
    _write_text_preserve_mode(jb.scheme_selection, jetbrains.select("scheme", name, selection_text))
    actions.append(f"selected the {palette.name} UI theme and editor scheme {user_scheme}")

    # Name the local repository as the plugin's update source, so the IDE stops warning that it
    # cannot tell where the plugin came from. Other plugins' sources stay as they are.
    _write_text_preserve_mode(jb.repository, jetbrains.build_update_repository(palette, jb.jar.as_uri()))
    sources_text, host = _read(jb.update_sources), jb.repository.as_uri()
    current = jetbrains.update_source(sources_text)
    if not jb.names_repository(current) and "previous_update_source" not in state:
        state["previous_update_source"] = current
        state["created_update_sources"] = sources_text is None
    if not jb.names_repository(current):
        _write_text_preserve_mode(jb.update_sources, jetbrains.set_update_source(host, sources_text))
    actions.append(f"set the plugin's update source to {jb.repository}")
    return actions


def _uninstall_jetbrains(palette: Palette, jb: JetBrainsPaths, receipt: dict, guard: RollbackGuard) -> list[str]:
    actions: list[str] = []
    state = receipt.get("jetbrains", {})
    name = jetbrains.user_scheme_name(palette)
    user_scheme = jb.scheme_file(name)
    for p in (jb.jar, jb.laf, jb.scheme_selection, jb.update_sources, jb.repository, user_scheme):
        guard.capture(p)
    laf_text, selection_text = _read(jb.laf), _read(jb.scheme_selection)
    if jetbrains.selected("laf", laf_text) == jetbrains.THEME_ID:
        previous_laf = state.get("previous_laf")
        if previous_laf is None:
            jb.laf.unlink()
        else:
            _write_text_preserve_mode(jb.laf, previous_laf)
        actions.append(f"restored the previous IntelliJ UI theme in {jb.laf}")
    if jetbrains.selected("scheme", selection_text) == name:
        previous = state.get("previous_scheme")
        if previous:
            _write_text_preserve_mode(jb.scheme_selection, jetbrains.select("scheme", previous, selection_text))
        else:
            jb.scheme_selection.unlink()
        actions.append(f"restored the previous IntelliJ editor scheme in {jb.scheme_selection}")
    if state.get("created_scheme") and user_scheme.is_file():
        user_scheme.unlink()
        actions.append(f"removed IntelliJ scheme {user_scheme}")
    sources_text = _read(jb.update_sources)
    if jb.names_repository(jetbrains.update_source(sources_text)):
        restored = jetbrains.set_update_source(state.get("previous_update_source"), sources_text)
        if state.get("created_update_sources") and not jetbrains.has_update_sources(restored):
            jb.update_sources.unlink()
        else:
            _write_text_preserve_mode(jb.update_sources, restored)
        actions.append(f"restored the plugin's update source in {jb.update_sources}")
    if jb.repository.is_file():
        jb.repository.unlink()
        if not any(jb.repository.parent.iterdir()):
            jb.repository.parent.rmdir()
    if jb.jar.is_file() and _owned_plugin_jar(jb.jar):
        jb.jar.unlink()
        actions.append(f"removed IntelliJ theme plugin {jb.jar}")
    return actions


def uninstall(palette: Palette, paths: HostPaths | None = None, *, dry_run: bool = False) -> list[str]:
    """Cleanly remove Facet Dusk integrations while preserving unrelated user config."""
    hp = paths or HostPaths.from_env()
    actions: list[str] = []

    if dry_run:
        actions.append(f"[dry-run] strip managed blocks from {hp.bashrc}, {hp.inputrc}, {hp.tmux_conf}")
        actions.append(f"[dry-run] unset git include.path in {hp.gitconfig}")
        actions.append(f"[dry-run] remove {hp.target_dir}, symlink, Konsole scheme, and bat theme")
        return actions

    if _is_real_user_home(hp.home):
        running = _running_process_names()
        if "konsole" in running:
            raise RuntimeError("Close Konsole before removing its colorscheme.")
        if "intellij-idea" in running:
            raise RuntimeError("Close IntelliJ IDEA before restoring its theme and scheme.")

    with _transaction(hp) as guard:
        receipt_path, receipt = _profile_receipt(hp)
        for p in (
            receipt_path,
            hp.konsolerc,
            *_runtime_files(hp),
            hp.bashrc,
            hp.inputrc,
            hp.tmux_conf,
            hp.gitconfig,
            hp.local_bin / "facet-dusk-palette",
            hp.konsole_dir / f"{palette.slug}.colorscheme",
            hp.konsole_dir / "FacetDusk.profile",
            hp.fastfetch_default,
        ):
            guard.capture(p)
            if p.is_symlink() and p in (hp.konsolerc, hp.bashrc, hp.inputrc, hp.gitconfig, hp.tmux_conf, hp.konsole_dir / "FacetDusk.profile"):
                guard.capture(p.resolve())

        for rc in (hp.bashrc, hp.inputrc, hp.tmux_conf):
            if rc.is_file():
                before = rc.read_text(encoding="utf-8")
                after = strip_managed_blocks(before)
                if after != before:
                    _write_text_preserve_mode(rc, after)
                    actions.append(f"removed managed block from {rc}")

        if hp.gitconfig.is_file():
            git_include = str(hp.target_dir / "git" / "facet-dusk.gitconfig")
            proc = subprocess.run(
                ["git", "config", "--file", str(hp.gitconfig), "--get-all", "include.path"],
                capture_output=True,
                text=True,
            )
            if proc.returncode == 0 and git_include in proc.stdout.splitlines():
                subprocess.run(
                    ["git", "config", "--file", str(hp.gitconfig), "--fixed-value", "--unset-all", "include.path", git_include],
                    check=True,
                )
                actions.append(f"removed git include.path from {hp.gitconfig}")

        # Files and folders install created go too, but only managed paths, and a file only when
        # nothing but its seed is left, so anything added since keeps it.
        managed = (hp.bashrc, hp.inputrc, hp.tmux_conf, hp.gitconfig)
        allowed = {str(p) for p in managed} | {str(p.parent) for p in managed}
        for name in reversed(receipt.get("created", [])):
            path = Path(name)
            if name not in allowed or path.is_symlink():
                continue
            if path.is_file() and path.read_text(encoding="utf-8").strip() in ("", INPUTRC_SEED.strip()):
                path.unlink()
                actions.append(f"removed {path}, which install created")
            elif path.is_dir() and not any(path.iterdir()):
                path.rmdir()

        link_path = hp.local_bin / "facet-dusk-palette"
        if _owned_link(link_path, hp.target_dir / "bin/facet-dusk-palette"):
            link_path.unlink()
            actions.append(f"removed symlink {link_path}")

        scheme_file = hp.konsole_dir / f"{palette.slug}.colorscheme"
        if scheme_file.is_file():
            _check_generated_asset(scheme_file)
            scheme_file.unlink()
            actions.append(f"removed Konsole scheme {scheme_file}")

        prof_file = hp.konsole_dir / "FacetDusk.profile"
        krc = hp.konsolerc.read_text(encoding="utf-8") if hp.konsolerc.is_file() else ""
        active = ini_get(krc, "Desktop Entry", "DefaultProfile")
        if active == prof_file.name and "previous_default" in receipt:
            active = receipt["previous_default"]
            restored = (ini_set(krc, "Desktop Entry", "DefaultProfile", active) if active
                        else ini_unset(krc, "Desktop Entry", "DefaultProfile"))
            _write_text_preserve_mode(hp.konsolerc, restored)
        if (prof_file.is_file() and not prof_file.is_symlink() and active != prof_file.name
                and receipt.get("generated_profile") == hashlib.sha256(prof_file.read_bytes()).hexdigest()):
            prof_file.unlink()
        elif receipt and prof_file.is_file() and not prof_file.is_symlink():
            prof_text = prof_file.read_text(encoding="utf-8")
            for group, key, value in _profile_keys(palette):
                if key not in receipt.get("original_colors", {}).get(group, {}):
                    continue
                if ini_get(prof_text, group, key) != value:
                    continue
                old = receipt.get("original_colors", {}).get(group, {}).get(key)
                prof_text = ini_unset(prof_text, group, key) if old is None else ini_set(prof_text, group, key, old)
            _write_text_preserve_mode(prof_file, prof_text)
            actions.append(f"restored theme overrides in {prof_file}")

        bat_exe = _bat_binary()
        if bat_exe:
            bat_cfg = _bat_config_dir(bat_exe)
            bat_theme = bat_cfg / "themes" / f"{palette.slug}.tmTheme"
            if bat_theme.is_file():
                _check_generated_asset(bat_theme)
                guard.capture(bat_theme)
                cache = _bat_cache_dir(bat_exe)
                for filename in ("themes.bin", "syntaxes.bin", "metadata.yaml"):
                    guard.capture(cache / filename)
                bat_theme.unlink()
                env = {k: v for k, v in os.environ.items() if k not in ("BAT_THEME", "BAT_OPTS")}
                env["BAT_CONFIG_DIR"] = str(bat_cfg)
                env["BAT_CACHE_PATH"] = str(_bat_cache_dir(bat_exe))
                subprocess.run([bat_exe, "cache", "--build"], check=True, cwd="/", env=env, capture_output=True)
                actions.append(f"removed bat theme {bat_theme} and rebuilt cache")

        if hp.fastfetch_default.is_symlink():
            if Path(os.readlink(hp.fastfetch_default)) == hp.target_dir / "fastfetch" / "facet-dusk.jsonc":
                hp.fastfetch_default.unlink()
                actions.append(f"removed symlink {hp.fastfetch_default}")
        elif hp.fastfetch_default.is_file():
            ff_text = hp.fastfetch_default.read_text(encoding="utf-8", errors="ignore")
            if ff_text.startswith(f"// {HEADER}\n"):
                hp.fastfetch_default.unlink()
                actions.append(f"removed generated fastfetch config {hp.fastfetch_default}")

        jb = discover_jetbrains(hp)
        if jb and (receipt.get("jetbrains") or jb.jar.is_file()):
            actions += _uninstall_jetbrains(palette, jb, receipt, guard)

        receipt_path.unlink(missing_ok=True)
        owned = list(_runtime_files(hp))
        for dest in owned:
            dest.unlink(missing_ok=True)
        for directory in sorted({p.parent for p in owned}, reverse=True) + [hp.target_dir]:
            if directory.is_dir() and not any(directory.iterdir()):
                directory.rmdir()
        actions.append(f"removed managed runtime files from {hp.target_dir}")

    return actions


def _idea_colors_current(scheme: Path, palette: Palette) -> bool:
    text = jetbrains.resolve_partial_scheme(palette, scheme.read_text(encoding="utf-8"))
    return ET.canonicalize(text, strip_text=True) == ET.canonicalize(
        update_idea_icls(text, palette), strip_text=True
    )


def audit(palette: Palette, paths: HostPaths | None = None) -> dict[str, object]:
    """Read-only inspection of current workstation integration state."""
    hp = paths or HostPaths.from_env()
    bat_exe = _bat_binary()
    bat_themes: list[str] = []
    if bat_exe:
        proc = subprocess.run([bat_exe, "--list-themes"], capture_output=True, text=True)
        if proc.returncode == 0:
            bat_themes = [line.strip() for line in proc.stdout.splitlines() if line.strip()]

    idea_scheme = discover_idea_scheme(hp)
    jb = discover_jetbrains(hp)
    with tempfile.TemporaryDirectory(prefix="facet-dusk-audit-") as tmp:
        staged = Path(tmp)
        build_all(palette, staged)
        installed = {rel: hp.target_dir / rel for rel in RUNTIME_REL_PATHS}
        scheme = f"konsole/{palette.slug}.colorscheme"
        installed[scheme] = hp.konsole_dir / Path(scheme).name
        if bat_exe:
            theme = f"bat/{palette.slug}.tmTheme"
            installed[theme] = _bat_config_dir(bat_exe) / "themes" / Path(theme).name
        drift = [rel for rel, path in installed.items()
                 if not path.is_file() or path.read_bytes() != (staged / rel).read_bytes()]
    hooks = {}
    for path, body in _hooks(hp).items():
        content = path.read_text(encoding="utf-8") if path.is_file() else ""
        hooks[path] = content.count(BLOCK_BEGIN) == 1 and apply_managed_block("", body) in content
    git_include = str(hp.target_dir / "git/facet-dusk.gitconfig")
    includes = subprocess.run(["git", "config", "--file", str(hp.gitconfig), "--get-all",
                               "include.path"], capture_output=True, text=True)
    profile_path = hp.konsole_dir / "FacetDusk.profile"
    profile = profile_path.read_text(encoding="utf-8") if profile_path.is_file() else ""
    helper = hp.local_bin / "facet-dusk-palette"
    return {
        "drift": drift,
        "version": palette.version,
        "build": palette.build,
        "runtime_present": hp.target_dir.is_dir(),
        "bash_block": hooks[hp.bashrc],
        "inputrc_block": hooks[hp.inputrc],
        "tmux_block": hooks[hp.tmux_conf],
        "git_include": includes.returncode == 0 and includes.stdout.splitlines().count(git_include) == 1,
        "konsole_scheme": scheme not in drift,
        "konsole_profile": bool(profile) and all(
            ini_get(profile, group, key) == value for group, key, value in _profile_keys(palette)
        ),
        "konsole_default_profile": (
            ini_get(hp.konsolerc.read_text(encoding="utf-8"), "Desktop Entry", "DefaultProfile")
            if hp.konsolerc.is_file()
            else None
        ),
        "bat_theme_registered": palette.slug in bat_themes if bat_exe else None,
        "palette_symlink": _owned_link(helper, hp.target_dir / "bin/facet-dusk-palette")
                           and helper.is_file() and os.access(helper, os.X_OK),
        "fastfetch_default": _owned_link(hp.fastfetch_default, hp.target_dir / "fastfetch/facet-dusk.jsonc"),
        "idea_colors_current": _idea_colors_current(idea_scheme, palette) if idea_scheme else None,
        "idea_scheme": str(idea_scheme) if idea_scheme else None,
        **_audit_jetbrains(palette, jb),
    }


def _user_scheme_current(palette: Palette, text: str) -> bool:
    """Whether the user scheme shows the palette, as written or as the IDE re-saved it."""
    text = jetbrains.resolve_partial_scheme(palette, text)
    return ET.canonicalize(text, strip_text=True) == ET.canonicalize(
        jetbrains.build_user_scheme(palette, text), strip_text=True)


def _audit_jetbrains(palette: Palette, jb: JetBrainsPaths | None) -> dict[str, object]:
    if jb is None:
        return {"jetbrains_plugin": None, "jetbrains_selected": None, "jetbrains_scheme_current": None,
                "jetbrains_update_source": None}
    name = jetbrains.user_scheme_name(palette)
    scheme = _read(jb.scheme_file(name))
    return {
        "jetbrains_plugin": jb.jar.is_file() and jb.jar.read_bytes() == jetbrains.build_plugin_jar(palette),
        "jetbrains_selected": jetbrains.selected("laf", _read(jb.laf)) == jetbrains.THEME_ID
                              and jetbrains.selected("scheme", _read(jb.scheme_selection)) == name,
        "jetbrains_scheme_current": scheme is not None and _user_scheme_current(palette, scheme),
        "jetbrains_update_source": jb.names_repository(jetbrains.update_source(_read(jb.update_sources)))
                                   and _read(jb.repository)
                                   == jetbrains.build_update_repository(palette, jb.jar.as_uri()),
    }
