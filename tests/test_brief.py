from __future__ import annotations

import unittest
from datetime import date

from launch_brief import build_demo_brief, load_demo_artifacts
from launch_brief.normalizers import normalize_jira_issue


class NormalizeTests(unittest.TestCase):
    def test_normalize_jira_issue_maps_expected_fields(self) -> None:
        artifact = normalize_jira_issue(
            {
                "key": "LB-999",
                "summary": "Resolve checkout blocker",
                "detail": "Checkout errors still reproduce in staging.",
                "issue_type": "Task",
                "area": "Engineering",
                "status": "blocked",
                "assignee": "Casey Lin",
                "due_date": "2026-03-14",
                "updated_at": "2026-03-10T12:00:00",
                "blocked_by": "Payment API still returns 500s",
                "next_action": "Verify the patch in staging",
                "impact": "Customers could fail to complete checkout.",
                "severity": "high",
            }
        )

        self.assertEqual(artifact.artifact_type, "jira_issue")
        self.assertEqual(artifact.kind, "task")
        self.assertEqual(artifact.area, "Engineering")
        self.assertEqual(artifact.owner, "Casey Lin")
        self.assertEqual(artifact.citations[0].render(), "[jira:LB-999]")
        self.assertEqual(artifact.dependency, "Payment API still returns 500s")


class BriefGenerationTests(unittest.TestCase):
    def test_demo_brief_contains_required_sections_and_citations(self) -> None:
        brief = build_demo_brief(generated_at=date(2026, 3, 11))

        self.assertIn("# Launch Brief: Payments Launch", brief)
        self.assertIn("Overall status: Red", brief)
        self.assertIn("Recommendation: Hold", brief)
        self.assertIn("## 2. Launch Readiness Snapshot", brief)
        self.assertIn("## 7. Missing Context And Conflicts", brief)
        self.assertIn("[jira:LB-102]", brief)
        self.assertIn("[gdoc:Payments Launch Plan > Go/No-Go]", brief)
        self.assertIn("Conflict: Launch date appears as 2026-03-15 and 2026-03-16 across sources.", brief)

    def test_demo_artifacts_include_both_connectors(self) -> None:
        artifacts = load_demo_artifacts()
        connectors = {artifact.artifact_type for artifact in artifacts}
        self.assertEqual(connectors, {"jira_issue", "gdoc_finding"})


if __name__ == "__main__":
    unittest.main()
