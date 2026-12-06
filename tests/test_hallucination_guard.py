"""Regression tests: detect JD keywords that appear in output but not in the source resume."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from tailoring import detect_fabricated_keywords  # noqa: E402


class TestHallucinationGuard(unittest.TestCase):
    def test_flags_keyword_added_by_model(self):
        resume = "Senior PM. Led a team. Shipped B2B SaaS from 0 to 3M ARR."
        output = "Senior PM. Led a team. Shipped B2B SaaS. Utilized SQL for analysis."
        flagged = detect_fabricated_keywords(resume, output, ["B2B SaaS", "SQL"])
        self.assertIn("SQL", flagged)
        self.assertNotIn("B2B SaaS", flagged)

    def test_no_flag_when_keyword_was_in_resume(self):
        resume = "Data analyst. Wrote SQL queries daily."
        output = "Data analyst. Built SQL-driven reports."
        flagged = detect_fabricated_keywords(resume, output, ["SQL"])
        self.assertEqual(flagged, [])

    def test_case_insensitive(self):
        resume = "Worked with python."
        output = "Worked with Python and SQL."
        flagged = detect_fabricated_keywords(resume, output, ["Python", "SQL"])
        self.assertEqual(flagged, ["SQL"])

    def test_substring_does_not_false_positive(self):
        # "Git" must not match inside "digital"; "SEO" not inside "video".
        resume = "Managed digital campaigns and video content."
        output = "Managed digital campaigns and video content."
        flagged = detect_fabricated_keywords(resume, output, ["Git", "SEO"])
        self.assertEqual(flagged, [])

    def test_word_boundary_real_match_still_flagged(self):
        resume = "Managed digital products."
        output = "Managed digital products. Used Git daily."
        flagged = detect_fabricated_keywords(resume, output, ["Git"])
        self.assertEqual(flagged, ["Git"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
