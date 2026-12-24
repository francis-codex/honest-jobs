import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills" / "honest-jobs"
sys.path.insert(0, str(ROOT / "scripts"))
from check_cv import check  # noqa: E402

PROFILE = (ROOT / "assets" / "profile.example.md").read_text(encoding="utf-8")
CV = """# Ada Example
ada@example.com | https://github.com/ada-example

## Summary

Backend engineer who keeps a tracking API fast for 40 delivery companies.

## Skills

TypeScript, Node.js, PostgreSQL, Redis

## Experience

### Backend Engineer | Parcel Example | Mar 2023 – Present

- Cut the slowest endpoint from 900ms to 120ms with one index and a cache

### Junior Developer | Shop Example | Jan 2021 - Feb 2023

- Wrote the test suite, 85% coverage

## Education

### B.Sc. Computer Science | Example University | 2020
"""


class CheckCv(unittest.TestCase):
    def assertFails(self, cv, expected):
        found = check(PROFILE, cv)
        self.assertTrue(any(expected in x for x in found), f"{expected!r} not in {found}")

    def swap(self, old, new):
        self.assertIn(old, CV)
        return CV.replace(old, new)

    def test_honest_cv_passes(self):
        self.assertEqual(check(PROFILE, CV), [])

    def test_unlisted_skill(self):
        self.assertFails(self.swap("Redis\n", "Redis, Rust\n"), "skill not in the profile: rust")

    def test_inflated_number(self):
        self.assertFails(self.swap("85%", "95%"), "95%")

    def test_plus_sign_is_inflation(self):
        self.assertFails(self.swap("for 40 delivery", "for 40+ delivery"), "40+")

    def test_number_written_as_a_word(self):
        self.assertFails(self.swap("Backend engineer who", "Backend engineer, eight years, who"), "number not in the profile: 8")

    def test_limits_do_not_back_a_claim(self):
        self.assertFails(self.swap("for 40 delivery", "worth 60000 to delivery"), "60000")

    def test_promoted_title(self):
        self.assertFails(self.swap("### Backend Engineer", "### Senior Backend Engineer"), "heading differs")

    def test_stretched_dates(self):
        self.assertFails(self.swap("Jan 2021 - Feb", "Jan 2020 - Feb"), "heading differs")

    def test_invented_degree(self):
        self.assertFails(self.swap("### B.Sc.", "### M.Sc."), "education heading differs")

    def test_never_claim_inside_a_sentence(self):
        self.assertFails(self.swap("- Wrote the", "- As team lead, wrote the"), "team lead")

    def test_never_claim_matches_whole_words_only(self):
        self.assertEqual(check(PROFILE, self.swap("who keeps", "with good habits who keeps")), [])

    def test_unknown_link_and_email(self):
        self.assertFails(self.swap("github.com/ada-example", "github.com/someone"), "github.com/someone")
        self.assertFails(self.swap("ada@example.com", "bob@example.com"), "bob@example.com")

    def test_empty_inputs_never_pass(self):
        self.assertTrue(check(PROFILE, ""))
        self.assertTrue(check("", CV))

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            good, bad = Path(d, "good.md"), Path(d, "bad.md")
            good.write_text(CV, encoding="utf-8")
            bad.write_text(CV.replace("Redis\n", "Go\n"), encoding="utf-8")
            run = lambda cv: subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_cv.py"), str(ROOT / "assets" / "profile.example.md"), str(cv)],
                capture_output=True).returncode
            self.assertEqual([run(good), run(bad), run(Path(d, "missing.md"))], [0, 1, 2])


if __name__ == "__main__":
    unittest.main()
