import unittest

from sentinel import evaluate


THRESHOLDS = {
    "lidar_max_age": 0.25, "imu_max_age": 0.10, "odom_max_age": 0.15,
    "range_min": 0.12, "range_max": 12.0, "min_valid_returns": 4,
    "min_valid_ratio": 0.7, "max_accel_norm": 18.0,
    "max_gyro_norm": 4.0, "max_odom_speed": 2.0,
}


def payload(lidar_stamp=99.9, final_x=1.1):
    return {
        "now": 100.0, "thresholds": THRESHOLDS,
        "sensors": {
            "lidar": {"stamp": lidar_stamp, "ranges": [1.0, 1.5, 2.0, 3.0, 4.0]},
            "imu": {"stamp": 99.98, "accel": {"x": 0, "y": 0, "z": 9.8},
                    "gyro": {"x": 0, "y": 0, "z": 0.1}},
            "odometry": {"stamp": 99.96, "history": [
                {"stamp": 99.8, "position": {"x": 1.0, "y": 2.0}},
                {"stamp": 99.88, "position": {"x": 1.05, "y": 2.0}},
                {"stamp": 99.96, "position": {"x": final_x, "y": 2.0}}
            ]}
        }
    }


class SentinelTests(unittest.TestCase):
    def test_healthy_snapshot_passes(self):
        self.assertEqual(evaluate(payload())["overall"], "PASS")

    def test_stale_lidar_fails(self):
        report = evaluate(payload(lidar_stamp=99.0))
        self.assertEqual(report["overall"], "FAIL")
        self.assertFalse(report["ready_for_navigation_test"])

    def test_odom_jump_fails(self):
        self.assertEqual(evaluate(payload(final_x=2.0))["overall"], "FAIL")

    def test_report_contains_six_checks(self):
        self.assertEqual(len(evaluate(payload())["findings"]), 6)


if __name__ == "__main__":
    unittest.main()
