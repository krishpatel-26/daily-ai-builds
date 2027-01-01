import unittest

from fleetflow import FleetFlow, Zone


class FleetFlowTests(unittest.TestCase):
    def setUp(self):
        self.fleet = FleetFlow([Zone("aisle", 1), Zone("bay", 2)], lease_s=5)

    def test_first_request_is_granted(self):
        result = self.fleet.request("AMR-01", "aisle", "Q1", 1, 0)
        self.assertEqual(result["decision"], "GRANTED")

    def test_capacity_contention_is_queued(self):
        self.fleet.request("AMR-01", "aisle", "Q1", 1, 0)
        result = self.fleet.request("AMR-02", "aisle", "Q2", 5, 1)
        self.assertEqual(result["decision"], "QUEUED")

    def test_release_frees_zone(self):
        self.fleet.request("AMR-01", "aisle", "Q1", 1, 0)
        self.fleet.release("Q1", 2)
        result = self.fleet.request("AMR-02", "aisle", "Q2", 1, 3)
        self.assertEqual(result["decision"], "GRANTED")

    def test_expired_lease_frees_zone(self):
        self.fleet.request("AMR-01", "aisle", "Q1", 1, 0)
        result = self.fleet.request("AMR-02", "aisle", "Q2", 1, 6)
        self.assertEqual(result["decision"], "GRANTED")
        self.assertTrue(any(d["decision"] == "EXPIRED" for d in self.fleet.decisions))

    def test_zone_capacity_two(self):
        first = self.fleet.request("AMR-01", "bay", "Q1", 1, 0)
        second = self.fleet.request("AMR-02", "bay", "Q2", 1, 0)
        self.assertEqual(first["decision"], "GRANTED")
        self.assertEqual(second["decision"], "GRANTED")

    def test_duplicate_request_is_rejected(self):
        self.fleet.request("AMR-01", "aisle", "Q1", 1, 0)
        with self.assertRaises(ValueError):
            self.fleet.request("AMR-01", "aisle", "Q1", 1, 1)

    def test_unknown_zone_is_rejected(self):
        with self.assertRaises(ValueError):
            self.fleet.request("AMR-01", "missing", "Q1", 1, 0)

    def test_invalid_lease_is_rejected(self):
        with self.assertRaises(ValueError):
            FleetFlow([Zone("aisle")], lease_s=0)


if __name__ == "__main__":
    unittest.main()
