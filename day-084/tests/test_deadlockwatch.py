import unittest

from deadlockwatch import detect_deadlocks


class DeadlockWatchTests(unittest.TestCase):
    def test_acyclic_waits_have_no_deadlock(self):
        result = detect_deadlocks(
            ["A", "B", "C"],
            [{"robot": "A", "waits_for": "B"}, {"robot": "C", "waits_for": "B"}],
        )
        self.assertEqual(result["status"], "NO_CYCLE_DETECTED")

    def test_three_robot_cycle_is_detected(self):
        result = detect_deadlocks(
            ["A", "B", "C"],
            [
                {"robot": "A", "waits_for": "B"},
                {"robot": "B", "waits_for": "C"},
                {"robot": "C", "waits_for": "A"},
            ],
        )
        self.assertEqual(result["status"], "DEADLOCK_POTENTIAL")
        self.assertEqual(result["robots_in_cycles"], ["A", "B", "C"])

    def test_tail_node_is_not_marked_as_cycle_member(self):
        result = detect_deadlocks(
            ["A", "B", "C", "D"],
            [
                {"robot": "A", "waits_for": "B"},
                {"robot": "B", "waits_for": "C"},
                {"robot": "C", "waits_for": "A"},
                {"robot": "D", "waits_for": "C"},
            ],
        )
        self.assertEqual(result["robots_in_cycles"], ["A", "B", "C"])

    def test_duplicate_edges_are_deduplicated(self):
        result = detect_deadlocks(
            ["A", "B"],
            [{"robot": "A", "waits_for": "B"}, {"robot": "A", "waits_for": "B"}],
        )
        self.assertEqual(result["edge_count"], 1)

    def test_unknown_robot_is_rejected(self):
        with self.assertRaises(ValueError):
            detect_deadlocks(["A"], [{"robot": "A", "waits_for": "B"}])

    def test_self_dependency_is_rejected(self):
        with self.assertRaises(ValueError):
            detect_deadlocks(["A"], [{"robot": "A", "waits_for": "A"}])

    def test_multiple_disjoint_cycles_are_reported(self):
        result = detect_deadlocks(
            ["A", "B", "C", "D"],
            [
                {"robot": "A", "waits_for": "B"},
                {"robot": "B", "waits_for": "A"},
                {"robot": "C", "waits_for": "D"},
                {"robot": "D", "waits_for": "C"},
            ],
        )
        self.assertEqual(len(result["deadlock_cycles"]), 2)


if __name__ == "__main__":
    unittest.main()
