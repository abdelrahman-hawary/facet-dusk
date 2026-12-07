"""Single Source of Truth loader and semantic token resolver for Facet Dusk."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from facet_dusk.release import current
from facet_dusk.color import ANSI_SLOT_NAMES, hex_to_rgb, mix_srgb, norm_hex

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PALETTE_PATH = REPO_ROOT / "palette" / "facet-dusk.json"


@dataclass(frozen=True)
class DerivedSpec:
    name: str
    hex: str
    source: str
    into: str
    weight: float
    purpose: str


class Palette:
    """Validated, immutable palette model derived from `palette/facet-dusk.json`."""

    def __init__(self, path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        self.path = path
        self.raw = raw
        self.name: str = str(raw["name"])
        self.slug: str = str(raw["slug"])
        self.id: str = str(raw["id"])
        release = current()
        self.version = release.version
        self.build = release.build
        if not self.slug.isalnum():
            raise ValueError("Palette slug must contain only letters and digits.")

        self.families: dict[str, dict[str, str]] = {
            fam: {
                tier: norm_hex(hex_val)
                for tier, hex_val in tiers.items()
            }
            for fam, tiers in raw["families"].items()
        }
        self.text_tier: dict[str, str] = {
            fam: str(raw["text_tier"][fam]) for fam in self.families
        }

        self.foundation: dict[str, str] = {}
        self.foundation_purpose: dict[str, str] = {}
        for key, entry in raw["foundation"].items():
            self.foundation[key] = norm_hex(entry["hex"])
            self.foundation_purpose[key] = str(entry.get("purpose", ""))

        self.derived: dict[str, DerivedSpec] = {}
        for name, spec in raw["derived"].items():
            src_hex = self._resolve_family_tier(spec["from"])
            into_hex = self.foundation[spec["into"]]
            weight = float(spec["weight"])
            self.derived[name] = DerivedSpec(
                name=name,
                hex=mix_srgb(src_hex, into_hex, weight),
                source=str(spec["from"]),
                into=str(spec["into"]),
                weight=weight,
                purpose=str(spec.get("purpose", "")),
            )

        faint_cfg = raw["faint"]
        self.faint_toward: str = self.foundation[str(faint_cfg["toward"])]
        self.faint_weight: float = float(faint_cfg["weight"])
        self.faint_purpose: str = str(faint_cfg.get("purpose", ""))

        self.ansi_refs: list[str] = [str(ref) for ref in raw["ansi"]]
        if len(self.ansi_refs) != 16:
            raise ValueError(f"Expected 16 ANSI entries, found {len(self.ansi_refs)}")
        self.ansi: list[str] = [self.resolve(ref) for ref in self.ansi_refs]

        self.role_refs: dict[str, str] = {
            str(k): str(v) for k, v in raw["roles"].items()
        }
        self.roles: dict[str, str] = {
            k: self.resolve(ref) for k, ref in self.role_refs.items()
        }

        icons = raw.get("jetbrains_icons", {})
        self.jetbrains_icons: dict[str, str] = {
            norm_hex(source): str(target) for source, target in icons.get("map", {}).items()
        }
        for target in self.jetbrains_icons.values():
            ref, _, weight = target.partition("*")
            self.resolve(ref)
            if weight and not 0.0 < float(weight) < 1.0:
                raise ValueError(f"Icon mix weight must be between 0 and 1: {target!r}")

    def _resolve_family_tier(self, ref: str) -> str:
        fam, tier = ref.split(".", 1)
        if fam not in self.families or tier not in self.families[fam]:
            raise KeyError(f"Unknown family tier reference: {ref!r}")
        return self.families[fam][tier]

    def resolve(self, ref: str) -> str:
        """Resolve `@foundation`, `~derived`, `family.tier`, or `family` tokens."""
        if ref.startswith("@"):
            token = ref[1:]
            if token not in self.foundation:
                raise KeyError(f"Unknown foundation reference: {ref!r}")
            return self.foundation[token]
        if ref.startswith("~"):
            token = ref[1:]
            if token not in self.derived:
                raise KeyError(f"Unknown derived reference: {ref!r}")
            return self.derived[token].hex
        if "." in ref:
            return self._resolve_family_tier(ref)
        if ref in self.families:
            return self.families[ref][self.text_tier[ref]]
        raise KeyError(f"Invalid palette reference: {ref!r}")

    def faint(self, hex_color: str) -> str:
        """Compute SGR 2 faint color toward the configured canvas."""
        return mix_srgb(norm_hex(hex_color), self.faint_toward, self.faint_weight)

    def ansi_index(self, hex_color: str) -> int | None:
        """Return the 0..15 ANSI slot index for an exact palette color, or None."""
        target = norm_hex(hex_color)
        try:
            return self.ansi.index(target)
        except ValueError:
            return None

    def label_of(self, hex_color: str) -> str:
        """Human-readable token label for documentation and resolved exports."""
        target = norm_hex(hex_color)
        for fam, tiers in self.families.items():
            if target == tiers["normal"]:
                return fam.capitalize()
            if target == tiers["bright"]:
                return f"{fam.capitalize()} Bright"
        for key, val in self.foundation.items():
            if target == val:
                return key.replace("_", " ")
        for key, spec in self.derived.items():
            if target == spec.hex:
                return key.replace("_", " ")
        return ""

    def allowed_hexes(self) -> set[str]:
        """Return every hex value allowed in any generated artifact."""
        allowed = set(self.ansi) | set(self.foundation.values())
        for tiers in self.families.values():
            allowed.update(tiers.values())
        allowed.update(spec.hex for spec in self.derived.values())
        allowed.update(self.faint(c) for c in self.ansi[:8])
        allowed.add(self.faint(self.roles["konsole.foreground"]))
        allowed.add(self.faint(self.foundation["text_primary"]))
        return allowed

    def to_resolved_dict(self) -> dict[str, Any]:
        """Serialize resolved ANSI, derived, faint, and role tables."""
        return {
            "name": self.name,
            "slug": self.slug,
            "version": self.version,
            "build": self.build,
            "ansi": [
                {"index": i, "slot": ANSI_SLOT_NAMES[i], "ref": self.ansi_refs[i], "hex": h}
                for i, h in enumerate(self.ansi)
            ],
            "derived": {
                k: {
                    "hex": spec.hex,
                    "from": spec.source,
                    "into": spec.into,
                    "weight": spec.weight,
                    "purpose": spec.purpose,
                }
                for k, spec in self.derived.items()
            },
            "faint": {h: self.faint(h) for h in self.ansi[:8]},
            "roles": {
                k: {"ref": self.role_refs[k], "hex": v}
                for k, v in self.roles.items()
            },
        }
