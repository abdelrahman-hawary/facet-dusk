"""Official local Git tags are the release ledger. Builds only read it."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import fcntl
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TAG = re.compile(r"v([1-9]\d{3})\.(0[1-9]|1[0-2])\.([1-9]\d*)")


@dataclass(frozen=True)
class Release:
    version: str
    build: int


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def _tags(repo: Path, *filters: str) -> list[str]:
    tags = _git(repo, "tag", "--list", "--sort=version:refname", *filters)
    return [tag for tag in tags.splitlines() if TAG.fullmatch(tag)]


def _last_release(repo: Path, tags: list[str]) -> Release:
    if not tags:
        return Release("unreleased", 0)
    version = tags[-1][1:]
    subject = _git(repo, "tag", "--list", tags[-1], "--format=%(contents:subject)")
    match = re.fullmatch(rf"Facet Dusk {re.escape(version)} · Build ([1-9]\d*)", subject)
    if not match:
        raise ValueError(f"Invalid release metadata on {tags[-1]}")
    return Release(version, int(match[1]))


def current(repo: Path = ROOT) -> Release:
    if not (repo / ".git").exists() or not _tags(repo):
        return Release("unreleased", 0)
    tags = _tags(repo, "--merged", "HEAD")
    return _last_release(repo, tags)


def finalize(repo: Path, when: date, *, expected_head: str | None = None) -> Release:
    """Record a verified clean revision exactly once across local worktrees."""
    git_dir = _git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    fd = os.open(git_dir, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        head = _git(repo, "rev-parse", "HEAD")
        if expected_head is not None and expected_head != head:
            raise ValueError("HEAD changed during verification.")
        if _git(repo, "status", "--porcelain"):
            raise ValueError("Commit all changes before finalizing a release.")
        tags = _tags(repo)
        previous = _last_release(repo, tags)
        if _git(repo, "rev-parse", "--is-shallow-repository") == "true" or previous.build != len(tags):
            raise ValueError("A release requires the full official history.")
        if tags != _tags(repo, "--merged", head):
            raise ValueError("Release history must include every previous official release.")
        if _tags(repo, "--points-at", head):
            raise ValueError("This commit already has an official release.")
        month = when.strftime("%Y.%m")
        if tags and month < tags[-1][1:8]:
            raise ValueError("Release month predates the latest official release.")
        sequence = int(previous.version.split(".")[-1]) + 1 if previous.version.startswith(month + ".") else 1
        result = Release(f"{month}.{sequence}", previous.build + 1)
        _git(repo, "tag", "-a", f"v{result.version}", head, "-m",
             f"Facet Dusk {result.version} · Build {result.build}")
        return result
    finally:
        os.close(fd)
