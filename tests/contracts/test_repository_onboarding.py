"""Offline tests of repository onboarding evidence checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from repository_onboarding_reference import collisions, gaps, initialization_target


class RepositoryOnboardingTests(unittest.TestCase):
    def test_name_variants(self):
        names = ["oss-research-lab", "OSS_Research_Lab.", "other"]
        self.assertEqual(collisions(names[0], names), names[:2])

    def test_safe_directory(self):
        with TemporaryDirectory() as temporary:
            home = Path(temporary)
            bench = home / "bench"
            existing = bench / "existing"
            (existing / ".git").mkdir(parents=True)
            for target in (home, bench, bench / "../outside", existing / "nested"):
                with self.subTest(target=target), self.assertRaises(ValueError):
                    initialization_target(target, bench, home)
            self.assertEqual(initialization_target(bench / "new", bench, home),
                             (bench / "new").resolve())

    def test_each_attestation_must_be_verified(self):
        full = dict.fromkeys(gaps({}), True)
        self.assertEqual(gaps(full), [])
        for field in full:
            with self.subTest(field=field):
                self.assertEqual(gaps(dict(full, **{field: "unknown"})), [field])
