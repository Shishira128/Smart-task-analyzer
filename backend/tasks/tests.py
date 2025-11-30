
from django.test import TestCase
from .scoring import calculate_task_score, detect_cycles

class ScoringTests(TestCase):
    def test_quick_win_higher_than_long_task(self):
        t1 = {"id":1,"title":"small","due_date":None,"importance":5,"estimated_hours":0.5}
        t2 = {"id":2,"title":"big","due_date":None,"importance":5,"estimated_hours":5}
        s1,_ = calculate_task_score(t1)
        s2,_ = calculate_task_score(t2)
        self.assertGreater(s1, s2)

    def test_overdue_boost(self):
        t = {"id":1,"title":"overdue","due_date":"2000-01-01","importance":5,"estimated_hours":2}
        s,_ = calculate_task_score(t)
        self.assertGreaterEqual(s, 60)

    def test_cycle_detection(self):
        tasks = [{"id":1,"dependencies":[2]},{"id":2,"dependencies":[1]}]
        cycles = detect_cycles(tasks)
        self.assertIn(1, cycles)
        self.assertIn(2, cycles)
