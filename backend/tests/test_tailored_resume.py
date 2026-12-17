import os
import unittest

# The service client is initialized at import time; a placeholder key is enough
# because these tests exercise only pure local normalization functions.
os.environ.setdefault("AI_PROVIDER", "gemini")
os.environ.setdefault("GEMINI_API_KEY", "unit-test-placeholder")

from openai_service import _build_role_headline, _normalize_skills, _normalize_tailored_resume_payload


class RoleAwareResumeTests(unittest.TestCase):
    def test_ai_engineer_headline_uses_selected_role_and_source_evidence(self):
        headline = _build_role_headline(
            "AI Engineer",
            "Python FastAPI REST APIs LLM applications Generative AI",
        )
        self.assertTrue(headline.startswith("Aspiring AI Engineer"))
        self.assertIn("Python", headline)
        self.assertNotIn("Intern", headline)

    def test_ml_engineer_alias_expands_to_machine_learning_engineer(self):
        headline = _build_role_headline(
            "ML Engineer",
            "Python scikit-learn supervised learning model evaluation",
        )
        self.assertTrue(headline.startswith("Aspiring Machine Learning Engineer"))
        self.assertIn("Scikit-learn", headline)

    def test_ai_ml_engineer_role_is_not_mislabelled_as_ml_engineer(self):
        headline = _build_role_headline("AI/ML Engineer", "Python FastAPI")
        self.assertTrue(headline.startswith("Aspiring AI/ML Engineer"))

    def test_degree_override_replaces_only_degree_and_preserves_source_details(self):
        source = """Deepanshu Maheshwari
EDUCATION
Bachelor of Engineering in Artificial Intelligence and Machine Learning | Indore Institute of Science and Technology | 2024 - 2027
CGPA: 7.67 / 10
"""
        payload = {
            "name": "Deepanshu Maheshwari",
            "headline": "AI / ML Engineering Intern | Python",
            "summary": "AI and machine learning student with Python projects.",
            "education": [],
        }
        result = _normalize_tailored_resume_payload(
            payload,
            source,
            "AI Engineer",
            "B.Tech in Artificial Intelligence & Machine Learning",
        )
        self.assertEqual(
            result["education"][0]["degree"],
            "B.Tech in Artificial Intelligence & Machine Learning",
        )
        self.assertIn("Indore Institute", result["education"][0]["institution"])
        self.assertIn("7.67", " ".join(result["education"][0]["details"]))
        self.assertTrue(result["headline"].startswith("Aspiring AI Engineer"))

    def test_degree_is_not_changed_without_explicit_override(self):
        source = """Deepanshu Maheshwari
EDUCATION
Bachelor of Engineering | Indore Institute of Science and Technology | 2024 - 2027
"""
        result = _normalize_tailored_resume_payload(
            {"name": "Deepanshu Maheshwari", "education": []},
            source,
            "AI Engineer",
        )
        self.assertEqual(result["education"][0]["degree"], "Bachelor of Engineering")

    def test_react_is_routed_to_frontend_category(self):
        result = _normalize_skills({
            "Backend & APIs": ["FastAPI", "React", "REST APIs"],
            "Programming Languages": ["Python"],
        })
        groups = {item["category"]: item["skills"] for item in result}
        self.assertIn("React", groups["Frontend"])
        self.assertNotIn("React", groups["Backend & APIs"])
        self.assertIn("FastAPI", groups["Backend & APIs"])
        self.assertIn("REST APIs", groups["Backend & APIs"])
        self.assertIn("Python", groups["Programming Languages"])

    def test_known_skill_categories_are_normalized_and_merged(self):
        result = _normalize_skills([
            {"category": "Backend & APIs", "skills": ["SQLAlchemy", "React.js", "Next.js"]},
            {"category": "Frontend", "skills": ["React", "Tailwind CSS"]},
            {"category": "Other Skills", "skills": ["Domain Knowledge"]},
        ])
        groups = {item["category"]: item["skills"] for item in result}
        self.assertIn("SQLAlchemy", groups["Backend & APIs"])
        self.assertIn("React.js", groups["Frontend"])
        self.assertIn("Next.js", groups["Frontend"])
        self.assertIn("React", groups["Frontend"])
        self.assertIn("Tailwind CSS", groups["Frontend"])
        self.assertIn("Domain Knowledge", groups["Other Skills"])

    def test_database_and_ml_skills_receive_deterministic_categories(self):
        result = _normalize_skills({
            "Backend & APIs": ["PostgreSQL", "Scikit-learn", "Pandas"],
        })
        groups = {item["category"]: item["skills"] for item in result}
        self.assertIn("PostgreSQL", groups["Databases"])
        self.assertIn("Scikit-learn", groups["AI & ML"])
        self.assertIn("Pandas", groups["Data & Analytics"])

    def test_unknown_skills_keep_the_model_supplied_category(self):
        result = _normalize_skills({"Specialized Skills": ["Domain Knowledge X"]})
        self.assertEqual(result, [{
            "category": "Specialized Skills",
            "skills": ["Domain Knowledge X"],
        }])


    def test_category_aliases_merge_into_canonical_groups(self):
        from openai_service import _normalize_skills

        result = _normalize_skills([
            {"category": "Programming", "skills": ["Python"]},
            {"category": "Programming Languages", "skills": ["JavaScript"]},
            {"category": "ML / AI", "skills": ["LLM Applications"]},
            {"category": "AI & ML", "skills": ["Scikit-learn"]},
            {"category": "Data Skills", "skills": ["EDA"]},
            {"category": "Data & Analytics", "skills": ["Pandas"]},
        ])

        by_category = {item["category"]: item["skills"] for item in result}
        self.assertEqual(len(result), 3)
        self.assertCountEqual(
            by_category["Programming Languages"], ["Python", "JavaScript"]
        )
        self.assertCountEqual(
            by_category["AI & ML"], ["LLM Applications", "Scikit-learn"]
        )
        self.assertCountEqual(
            by_category["Data & Analytics"], ["EDA", "Pandas"]
        )

    def test_html_css_compound_skill_routes_to_frontend(self):
        from openai_service import _normalize_skills

        result = _normalize_skills([
            {"category": "Programming", "skills": ["HTML & CSS (Basic)", "Python"]},
            {"category": "Frontend", "skills": ["React"]},
        ])

        by_category = {item["category"]: item["skills"] for item in result}
        self.assertCountEqual(
            by_category["Frontend"], ["HTML & CSS (Basic)", "React"]
        )
        self.assertEqual(by_category["Programming Languages"], ["Python"])
        self.assertNotIn("Programming", by_category)


    def test_parenthetical_proficiency_suffix_keeps_known_skill_category(self):
        skills = _normalize_skills([
            {"category": "Libraries", "skills": ["OpenCV (Basic)", "NLTK"]},
        ])
        by_category = {group["category"]: group["skills"] for group in skills}
        self.assertIn("OpenCV (Basic)", by_category["AI & ML"])
        self.assertIn("NLTK", by_category["Libraries"])


    def test_scripting_is_not_grouped_as_a_programming_language(self):
        groups = _normalize_skills([
            {"category": "Programming Languages", "skills": ["Python", "Scripting"]}
        ])
        categories = {group["category"]: group["skills"] for group in groups}
        self.assertIn("Python", categories["Programming Languages"])
        self.assertIn("Scripting", categories["Other Technical Skills"])
        self.assertNotIn("Scripting", categories["Programming Languages"])


if __name__ == "__main__":
    unittest.main()
