import unittest

from ats_engine import (
    calculate_ats_score,
    get_role_profile,
    _has_phrase,
    _section_presence,
    _experience_project_score,
    _impact_score,
)

SAMPLE_RESUME = """
Alex Candidate
alex@example.com
github.com/alexcandidate

PROFESSIONAL SUMMARY
AI Engineer with Python, machine learning, generative AI and LLM experience.

TECHNICAL SKILLS
Python, PyTorch, FastAPI, SQL, RAG, embeddings, Git.

PROFESSIONAL EXPERIENCE
- Developed a Python API for model inference.
- Improved inference latency by 35% through model optimization.

PROJECTS
- Built a retrieval augmented generation application using embeddings.
- Integrated a FastAPI service and evaluated model responses.

EDUCATION
B.Tech in Computer Science, CGPA 8.1

CERTIFICATIONS
Machine Learning course completion
"""


class ATSEngineV2Tests(unittest.TestCase):

    def test_ai_engineering_maps_to_ai_engineer_profile(self):
        self.assertEqual(get_role_profile("AI ENGINEERING").name, "AI Engineer")

    def test_artificial_intelligence_engineer_alias(self):
        self.assertEqual(
            get_role_profile("Artificial Intelligence Engineer").name,
            "AI Engineer",
        )

    def test_java_does_not_match_javascript(self):
        self.assertFalse(_has_phrase("JavaScript developer", "java"))

    def test_java_matches_java(self):
        self.assertTrue(_has_phrase("Java developer", "java"))

    def test_sql_does_not_match_nosql(self):
        self.assertFalse(_has_phrase("NoSQL database", "sql"))

    def test_cplusplus_matches_exact_token(self):
        self.assertTrue(_has_phrase("Built a C++ application", "c++"))

    def test_section_headings_are_detected(self):
        result = _section_presence(SAMPLE_RESUME)
        self.assertTrue(result["summary"])
        self.assertTrue(result["skills"])
        self.assertTrue(result["experience"])
        self.assertTrue(result["projects"])
        self.assertTrue(result["education"])
        self.assertTrue(result["certifications"])

    def test_summary_keywords_are_not_experience_evidence(self):
        resume = (
            "SUMMARY\nAI Engineer Python machine learning\n"
            "EDUCATION\\nB.Tech"
        )
        profile = get_role_profile("AI Engineer")
        self.assertEqual(_experience_project_score(resume, profile), 0)

    def test_experience_and_project_evidence_is_scored(self):
        profile = get_role_profile("AI Engineer")
        self.assertGreater(_experience_project_score(SAMPLE_RESUME, profile), 0)

    def test_quantified_impact_is_detected(self):
        self.assertGreater(_impact_score(SAMPLE_RESUME), 0)

    def test_total_score_matches_breakdown(self):
        result = calculate_ats_score(SAMPLE_RESUME, "AI Engineering")
        total = sum(
            item["score"] for item in result["score_breakdown"].values()
        )
        maximum = sum(
            item["max"] for item in result["score_breakdown"].values()
        )
        self.assertEqual(total, result["score"])
        self.assertEqual(maximum, 100)
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)

    def test_score_is_reproducible(self):
        first = calculate_ats_score(SAMPLE_RESUME, "AI Engineering")
        second = calculate_ats_score(SAMPLE_RESUME, "AI Engineering")
        self.assertEqual(first["score"], second["score"])
        self.assertEqual(first["score_breakdown"], second["score_breakdown"])

    def test_keywords_have_evidence_lists(self):
        result = calculate_ats_score(SAMPLE_RESUME, "AI Engineering")
        self.assertIn("python", result["matched_keywords"])
        self.assertIsInstance(result["missing_keywords"], list)


if __name__ == "__main__":
    unittest.main()
