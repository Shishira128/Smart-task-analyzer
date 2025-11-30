import unittest
from tasks.scoring import calculate_task_score, detect_cycles
from tasks.utils import get_strategy_weights


class TestScoringAlgorithm(unittest.TestCase):

    def test_urgency_high(self):
        """Task with very near due date should have higher urgency component."""
        weights = get_strategy_weights("smart_balance")
        task = {
            "title": "Urgent Task",
            "due_date": "2025-01-01",
            "importance": 5,
            "estimated_hours": 2,
            "dependencies": []
        }

        score, explanation = calculate_task_score(task, weights)
        self.assertGreater(score, 0)
        self.assertIn("urgency", explanation)

    def test_importance_effect(self):
        """Task with higher importance should produce a higher score."""
        weights = get_strategy_weights("smart_balance")

        task_low = {
            "title": "Low",
            "due_date": "2025-12-31",
            "importance": 2,
            "estimated_hours": 2,
            "dependencies": []
        }
        task_high = {
            "title": "High",
            "due_date": "2025-12-31",
            "importance": 9,
            "estimated_hours": 2,
            "dependencies": []
        }

        score_low, _ = calculate_task_score(task_low, weights)
        score_high, _ = calculate_task_score(task_high, weights)

        self.assertGreater(score_high, score_low)

    def test_effort_penalty(self):
        """Tasks with larger effort should receive lower score (penalized)."""
        weights = get_strategy_weights("smart_balance")

        task_fast = {
            "title": "Quick",
            "due_date": "2025-12-31",
            "importance": 5,
            "estimated_hours": 1,
            "dependencies": []
        }
        task_slow = {
            "title": "Slow",
            "due_date": "2025-12-31",
            "importance": 5,
            "estimated_hours": 10,
            "dependencies": []
        }

        score_fast, _ = calculate_task_score(task_fast, weights)
        score_slow, _ = calculate_task_score(task_slow, weights)

        self.assertGreater(score_fast, score_slow)

    def test_cycle_detection(self):
        """Cycle detection should return IDs involved in circular dependency."""
        tasks = [
            {"id": 1, "dependencies": [2]},
            {"id": 2, "dependencies": [3]},
            {"id": 3, "dependencies": [1]},  # cycle here
        ]

        cycles = detect_cycles(tasks)
        self.assertIn(1, cycles)
        self.assertIn(2, cycles)
        self.assertIn(3, cycles)

    def test_strategy_weights_applied(self):
        """Ensure different strategies load different weight configs."""
        smart = get_strategy_weights("smart_balance")
        fastest = get_strategy_weights("fastest")
        deadline = get_strategy_weights("deadline")

        # Check keys exist
        for w in (smart, fastest, deadline):
            self.assertIn("urgency", w)
            self.assertIn("importance", w)
            self.assertIn("effort", w)
            self.assertIn("dependencies", w)

        # Ensure weights differ
        self.assertNotEqual(smart, fastest)
        self.assertNotEqual(fastest, deadline)
        self.assertNotEqual(smart, deadline)


if _name_ == "_main_":
    unittest.main()