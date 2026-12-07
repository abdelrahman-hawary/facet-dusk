"""Scoped configuration edits and rollback snapshots for workstation integration."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import tempfile

BLOCK_BEGIN = "# >>> facet-dusk (managed block, do not edit) >>>"
BLOCK_END = "# <<< facet-dusk <<<"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strip_managed_blocks(text: str) -> str:
    """Remove Facet Dusk managed blocks cleanly."""
    out: list[str] = []
    skipping = False
    for line in text.splitlines(keepends=True):
        stripped = line.rstrip("\r\n")
        if (stripped == BLOCK_BEGIN and skipping) or (stripped == BLOCK_END and not skipping):
            raise ValueError("Unbalanced Facet Dusk managed block")
        if skipping:
            if stripped == BLOCK_END:
                skipping = False
            continue
        if stripped == BLOCK_BEGIN:
            skipping = True
            continue
        out.append(line)
    if skipping:
        raise ValueError("Unterminated Facet Dusk managed block")
    return "".join(out)


def apply_managed_block(text: str, body: str) -> str:
    """Idempotently replace or append the single managed block at EOF."""
    cleaned = strip_managed_blocks(text)
    if cleaned and not cleaned.endswith("\n"):
        cleaned += "\n"
    block = f"{BLOCK_BEGIN}\n{body.rstrip()}\n{BLOCK_END}\n"
    return cleaned + block


def ini_get(text: str, group: str, key: str) -> str | None:
    """Read `key` under `[group]` in an INI/KConfig file, preserving case."""
    ingroup = False
    prefix = f"{key}="
    for raw_line in text.splitlines():
        line = raw_line.rstrip("\r\n")
        if line.startswith("[") and line.endswith("]"):
            ingroup = line == f"[{group}]"
        elif ingroup and line.startswith(prefix):
            return line[len(prefix):]
    return None


def ini_set(text: str, group: str, key: str, value: str) -> str:
    """Set `key=value` inside `[group]` without disturbing unrelated groups or comments."""
    lines = text.splitlines()
    out: list[str] = []
    ingroup = False
    seen_group = False
    wrote_key = False
    prefix = f"{key}="

    def append_to_group() -> None:
        # Keep the blank line that separates groups after the new key, not before it.
        at = len(out)
        while at > 0 and not out[at - 1].strip():
            at -= 1
        out.insert(at, f"{key}={value}")

    for line in lines:
        if line.startswith("[") and line.endswith("]"):
            if ingroup and not wrote_key:
                append_to_group()
                wrote_key = True
            ingroup = line == f"[{group}]"
            if ingroup:
                seen_group = True
            out.append(line)
            continue
        if ingroup and line.startswith(prefix):
            if not wrote_key:
                out.append(f"{key}={value}")
                wrote_key = True
            continue
        out.append(line)

    if not seen_group:
        if out and out[-1] != "":
            out.append("")
        out.append(f"[{group}]")
        out.append(f"{key}={value}")
    elif ingroup and not wrote_key:
        append_to_group()

    return ("\n".join(out) + "\n") if out else ""


def ini_unset(text: str, group: str, key: str) -> str:
    """Remove `key` under `[group]` and drop `[group]` if it becomes empty."""
    lines = text.splitlines()
    ingroup = False
    group_hdr: int | None = None
    drop: set[int] = set()
    touched = False
    prefix = f"{key}="

    for idx, line in enumerate(lines):
        if line.startswith("[") and line.endswith("]"):
            ingroup = line == f"[{group}]"
            if ingroup:
                group_hdr = idx
        elif ingroup and line.startswith(prefix):
            drop.add(idx)
            touched = True

    if touched and group_hdr is not None:
        end_idx = len(lines) - 1
        for idx in range(group_hdr + 1, len(lines)):
            if lines[idx].startswith("[") and lines[idx].endswith("]"):
                end_idx = idx - 1
                break
        has_remaining = any(
            idx not in drop and lines[idx].strip()
            for idx in range(group_hdr + 1, end_idx + 1)
        )
        if not has_remaining:
            for idx in range(group_hdr, end_idx + 1):
                drop.add(idx)
            if group_hdr > 0 and not lines[group_hdr - 1].strip():
                drop.add(group_hdr - 1)

    kept = [line for idx, line in enumerate(lines) if idx not in drop]
    return ("\n".join(kept) + "\n") if kept else ""


class RollbackGuard:
    """Ephemeral transactional snapshot with checksum verification and auto-cleanup."""

    def __init__(self) -> None:
        self._tmpdir = Path(tempfile.mkdtemp(prefix="facet-dusk-guard-"))
        self._records: list[tuple[Path, str, Path | str | None, int | None]] = []
        self._seen: set[Path] = set()

    def capture(self, path: Path) -> None:
        """Record pre-mutation state for `path` once, verifying copy integrity."""
        if path in self._seen:
            return
        self._seen.add(path)
        idx = len(self._records)
        if path.is_symlink():
            self._records.append((path, "symlink", os.readlink(path), None))
        elif path.exists() and not path.is_file():
            raise ValueError(f"Expected a regular file at {path}")
        elif path.is_file():
            raw = path.read_bytes()
            expected = _sha256_bytes(raw)
            snap = self._tmpdir / f"{idx}-file"
            shutil.copy2(path, snap)
            if _sha256_bytes(snap.read_bytes()) != expected:
                raise RuntimeError(f"Snapshot verification failed for {path}")
            self._records.append((path, "file", snap, os.stat(path).st_mode & 0o777))
        else:
            self._records.append((path, "absent", None, None))

    def rollback(self) -> None:
        """Restore every captured path in reverse order."""
        for path, kind, snap, mode in reversed(self._records):
            if path.is_symlink() or path.is_file():
                path.unlink(missing_ok=True)

            if kind == "absent":
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            if kind == "symlink":
                assert isinstance(snap, str)
                os.symlink(snap, path)
            elif kind == "file":
                assert isinstance(snap, Path)
                shutil.copy2(snap, path)
                if mode is not None:
                    path.chmod(mode)

    def cleanup(self) -> None:
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def __enter__(self) -> "RollbackGuard":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is not None:
            try:
                self.rollback()
            except OSError as rollback_error:
                raise RuntimeError(f"Rollback failed. Recovery files retained in {self._tmpdir}") from rollback_error
        self.cleanup()
