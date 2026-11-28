# AGENTS.md — Facet Dusk

- **Single Source of Truth**: Every color hex value belongs exclusively in `palette/facet-dusk.json`. Never hardcode hex values inside generators, runtime shell scripts, tests, or documentation.
- **No Build Clutter in Git**: Generated `build/` artifacts and Python `__pycache__/` stay untracked (use `python3 -B` and keep `.gitignore` clean). After `docs` or `palette/facet-dusk.json` edits, regenerate `docs/PALETTE.md` via `python3 -B -m facet_dusk docs`.
- **Safe Host Integration**: Installer mutations run inside `RollbackGuard`, modify only marked `# >>> facet-dusk ... <<<` blocks, Git `include.path`, color keys in `FacetDusk.profile`, and terminal/console keys in JetBrains `.icls` schemes. Never run installer against live Konsole or IntelliJ IDEA processes, never overwrite unrelated user settings, and verify in an isolated temporary `HOME`/`XDG_*` environment first.
- **Verification**: Run `python3 -B -m facet_dusk verify` (uses `unittest discover -s tests`) and confirm `python3 -B -m facet_dusk audit` reports all integrations active and clean.
