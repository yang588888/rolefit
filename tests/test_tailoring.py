"""
RoleFit core-logic tests — written RED first (TDD).
Seams under test (public interfaces only):
  1. JdExtractor.extract(jd_text) -> list[str]
  2. TailorEngine.tailor(resume, jd, llm-client) -> dict
  3. build_prompt(resume, extractor) -> str
No implementation details are tested.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from tailoring import JdExtractor, TailorEngine, build_prompt  # noqa: E402


class FakeLLM:
    """Test double at the LLM seam — returns a fixed, known-good result."""
    def __init__(self, response=None):
        self.response = response or "TAILORED_RESUME_TEXT"
        self.calls = []

    def complete(self, prompt):
        self.calls.append(prompt)
        return self.response


class TestJdExtractor(unittest.TestCase):
    """Seam 1: keyword extraction from a job description."""

    def test_extracts_known_technical_and_soft_keywords(self):
        jd = (
            "We are hiring a Senior Product Manager. You will drive product-led growth, "
            "work with cross-functional teams, own B2B SaaS roadmap, and use SQL analytics. "
            "Requirements: 5+ years experience, stakeholder management, A/B testing."
        )
        result = JdExtractor.extract(jd)
        expected = ["product-led growth", "cross-functional", "B2B SaaS", "SQL", "stakeholder management", "A/B testing"]
        for kw in expected:
            self.assertIn(kw, result, f"expected keyword '{kw}' in {result}")

    def test_is_case_insensitive(self):
        lower = JdExtractor.extract("experience with sql and python")
        upper = JdExtractor.extract("experience with SQL and PYTHON")
        self.assertEqual(lower, upper)

    def test_deduplicates_keywords(self):
        result = JdExtractor.extract("SQL sql SQL, python. Python!")
        self.assertEqual(result.count("SQL"), 1)
        self.assertEqual(result.count("Python"), 1)

    def test_empty_jd_returns_empty(self):
        self.assertEqual(JdExtractor.extract(""), [])
        self.assertEqual(JdExtractor.extract("   "), [])

    def test_discovers_keywords_outside_fixed_vocabulary(self):
        # Domain terms not in the known list must still be captured.
        jd = "You will build services in Go and Rust, deploy with Terraform and CI/CD pipelines."
        result = JdExtractor.extract(jd)
        for kw in ["Go", "Rust", "Terraform", "CI/CD"]:
            self.assertIn(kw, result, f"expected discovered keyword '{kw}' in {result}")

    def test_does_not_false_positive_on_substrings(self):
        # "Git" must not be extracted from "digital".
        result = JdExtractor.extract("Manage digital content and video production.")
        self.assertNotIn("Git", result)
        self.assertNotIn("SEO", result)

    def test_deduplicates_compound_and_its_prefix(self):
        result = JdExtractor.extract("We need product-led growth and event-driven architecture experience.")
        # compound forms should not also yield their hyphenated prefix separately
        self.assertIn("product-led growth", result)
        self.assertNotIn("product-led", result)
        self.assertIn("event-driven", result)

    def test_ignores_generic_job_title_words(self):
        result = JdExtractor.extract(
            "We need a Senior Product Leader to join our team. "
            "You will work with Go and Kubernetes."
        )
        for noise in ["Product", "Leader", "Senior", "Join", "Team"]:
            self.assertNotIn(noise, result)
        self.assertIn("Go", result)


class TestBuildPrompt(unittest.TestCase):
    """Seam 3: prompt instructs the model to preserve detail — the core differentiator."""

    def test_prompt_contains_preservation_instruction(self):
        prompt = build_prompt("My resume text", ["SQL", "B2B SaaS"])
        self.assertIn("Do NOT remove", prompt)
        self.assertIn("SQL", prompt)
        self.assertIn("My resume text", prompt)

    def test_prompt_explicitly_requires_full_sentences(self):
        # flash model compresses bullets into fragments unless told to keep full sentences
        prompt = build_prompt("My resume text", ["SQL"])
        self.assertIn("full sentence", prompt.lower())
        self.assertIn("length", prompt.lower())


class TestTailorEngine(unittest.TestCase):
    """Seam 2: tailoring through an injected LLM — public behavior only."""

    def test_returns_tailored_text_and_keywords(self):
        engine = TailorEngine()
        llm = FakeLLM()
        result = engine.tailor("Senior PM, led team, shipped B2B SaaS", "Need B2B SaaS and SQL", llm)
        self.assertEqual(result["tailored"], "TAILORED_RESUME_TEXT")
        self.assertIn("B2B SaaS", result["keywords"])
        self.assertEqual(len(llm.calls), 1)

    def test_match_score_is_zero_to_100(self):
        engine = TailorEngine()
        llm = FakeLLM()
        result = engine.tailor("resume", "job with SQL and python", llm)
        self.assertIsInstance(result["match_score"], int)
        self.assertGreaterEqual(result["match_score"], 0)
        self.assertLessEqual(result["match_score"], 100)

    def test_match_summary_names_present_and_missing_keywords(self):
        engine = TailorEngine()
        llm = FakeLLM()
        result = engine.tailor("Experienced in SQL and B2B SaaS.", "Need SQL, B2B SaaS and Python", llm)
        summary = result["match_summary"]
        self.assertIn("SQL", summary)
        self.assertIn("Python", summary)
        self.assertTrue(any(w in summary.lower() for w in ["strong", "missing", "match", "already"]))

    def test_propagates_llm_failure_as_safe_result_error(self):
        class BrokenLLM:
            def complete(self, prompt):
                raise RuntimeError("secret api key sk-123 leaked")
        engine = TailorEngine()
        result = engine.tailor("resume", "jd", BrokenLLM())
        self.assertIn("error", result)
        self.assertNotIn("sk-123", result["error"])
        self.assertNotIn("secret", result["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
