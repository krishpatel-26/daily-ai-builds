import unittest

from routeguard import RouteGuard, RouteGuardConfig


class RouteGuardTests(unittest.TestCase):
    def test_healthy_route_completes(self):
        samples = [
            {"t_s": 0, "remaining_m": 4.0, "cross_track_m": 0.1, "heartbeat_age_s": 0.2, "nav2_status": "ACTIVE"},
            {"t_s": 2, "remaining_m": 0.05, "cross_track_m": 0.1, "heartbeat_age_s": 0.2, "nav2_status": "SUCCEEDED"},
        ]
        self.assertEqual(RouteGuard().evaluate(samples)["state"], "COMPLETED")

    def test_stalled_route_requests_recovery(self):
        samples = [
            {"t_s": 0, "remaining_m": 5.0, "cross_track_m": 0.1, "heartbeat_age_s": 0.2, "nav2_status": "ACTIVE"},
            {"t_s": 9, "remaining_m": 4.98, "cross_track_m": 0.1, "heartbeat_age_s": 0.2, "nav2_status": "ACTIVE"},
        ]
        result = RouteGuard(RouteGuardConfig(stuck_timeout_s=8)).evaluate(samples)
        self.assertEqual(result["state"], "RECOVERY_REQUIRED")

    def test_stale_heartbeat_aborts(self):
        samples = [
            {"t_s": 0, "remaining_m": 5.0, "cross_track_m": 0.1, "heartbeat_age_s": 3.0, "nav2_status": "ACTIVE"}
        ]
        self.assertEqual(RouteGuard().evaluate(samples)["state"], "ABORTED")

    def test_excessive_deviation_requests_recovery(self):
        samples = [
            {"t_s": 0, "remaining_m": 5.0, "cross_track_m": 0.8, "heartbeat_age_s": 0.2, "nav2_status": "ACTIVE"}
        ]
        self.assertEqual(RouteGuard().evaluate(samples)["state"], "RECOVERY_REQUIRED")

    def test_recovery_limit_escalates_to_abort(self):
        samples = [
            {"t_s": 0, "remaining_m": 5.0, "cross_track_m": 0.8, "heartbeat_age_s": 0.2, "nav2_status": "ACTIVE"}
        ]
        result = RouteGuard(RouteGuardConfig(max_recovery_attempts=2)).evaluate(samples, recovery_attempts=2)
        self.assertEqual(result["state"], "ABORTED")

    def test_non_monotonic_timestamps_are_rejected(self):
        samples = [
            {"t_s": 2, "remaining_m": 5.0, "cross_track_m": 0.1, "heartbeat_age_s": 0.2, "nav2_status": "ACTIVE"},
            {"t_s": 1, "remaining_m": 4.0, "cross_track_m": 0.1, "heartbeat_age_s": 0.2, "nav2_status": "ACTIVE"},
        ]
        with self.assertRaises(ValueError):
            RouteGuard().evaluate(samples)


if __name__ == "__main__":
    unittest.main()
