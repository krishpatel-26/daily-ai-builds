import math
import unittest

from docksense import evaluate, wrap_angle


def scenario(samples):
    return {
        "station": {"station_id": "T-01",
                    "target_pose": {"x": 1.0, "y": 1.0, "yaw": math.pi - 0.02},
                    "approach_heading_rad": math.pi - 0.02},
        "config": {"position_tolerance_m": 0.1, "heading_tolerance_deg": 5,
                   "approach_tolerance_deg": 8, "stable_samples_required": 2,
                   "max_settling_speed_mps": 0.05,
                   "max_settling_yaw_rate_radps": 0.05, "max_retries": 1},
        "samples": samples
    }


class DockSenseTests(unittest.TestCase):
    def test_angle_wrap_handles_pi_boundary(self):
        self.assertAlmostEqual(abs(wrap_angle(-math.pi + 0.01 - (math.pi - 0.01))), 0.02)

    def test_two_stable_samples_dock(self):
        samples = [
            {"stamp": 1, "pose": {"x": 1.02, "y": 1.01, "yaw": -math.pi + 0.01},
             "linear_speed_mps": 0.01, "yaw_rate_radps": 0.01},
            {"stamp": 2, "pose": {"x": 1.01, "y": 1.01, "yaw": -math.pi + 0.01},
             "linear_speed_mps": 0.01, "yaw_rate_radps": 0.01}
        ]
        self.assertEqual(evaluate(scenario(samples))["status"], "DOCKED")

    def test_misaligned_pose_does_not_dock(self):
        samples = [
            {"stamp": 1, "pose": {"x": 1.5, "y": 1.5, "yaw": 0.0},
             "linear_speed_mps": 0.0, "yaw_rate_radps": 0.0}
        ]
        self.assertEqual(evaluate(scenario(samples))["status"], "NOT_DOCKED")

    def test_non_increasing_timestamps_rejected(self):
        samples = [
            {"stamp": 2, "pose": {"x": 1, "y": 1, "yaw": 0},
             "linear_speed_mps": 0, "yaw_rate_radps": 0},
            {"stamp": 2, "pose": {"x": 1, "y": 1, "yaw": 0},
             "linear_speed_mps": 0, "yaw_rate_radps": 0}
        ]
        with self.assertRaises(ValueError):
            evaluate(scenario(samples))


if __name__ == "__main__":
    unittest.main()
