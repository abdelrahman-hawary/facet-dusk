import tempfile
import unittest
from datetime import date
from pathlib import Path
from subprocess import run

from facet_dusk.release import current, finalize


class ReleaseTests(unittest.TestCase):
    def test_only_explicit_release_advances_counters(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            def git(*args):
                run(["git", "-C", tmp, *args], check=True, capture_output=True)
            git("init", "-q")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.invalid")
            self.assertEqual(current(repo).build, 0)
            for day, expected, build in [(3, "2026.11.1", 1), (5, "2026.11.2", 2),
                                         (1, "2026.12.1", 3)]:
                git("commit", "--allow-empty", "-qm", "fixture")
                when = date(2026, 12 if build == 3 else 11, day)
                result = finalize(repo, when)
                self.assertEqual((result.version, result.build), (expected, build))
                self.assertEqual(current(repo), result)
                with self.assertRaises(ValueError):
                    finalize(repo, when)
            git("commit", "--allow-empty", "-qm", "next candidate")
            (repo / "pending").touch()
            with self.assertRaises(ValueError):
                finalize(repo, when)
