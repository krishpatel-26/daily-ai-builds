import unittest

from bridge import Bridge, Snapshot, State, run_scenario


class BridgeTests(unittest.TestCase):
    def test_normal_handshake_completes_and_rearms(self):
        b = Bridge(ack_timeout=3)
        b.step(Snapshot(0, plc_ready=True, permissive_ok=True))
        b.step(Snapshot(1, mission_request=True, plc_ready=True, permissive_ok=True))
        b.step(Snapshot(2, ack=True, plc_ready=True, permissive_ok=True))
        b.step(Snapshot(3, motion_enable=True, plc_ready=True, permissive_ok=True))
        b.step(Snapshot(4, motion_enable=True, mission_complete=True,
                        plc_ready=True, permissive_ok=True))
        self.assertEqual(b.state, State.COMPLETED)
        b.step(Snapshot(5, mission_request=False))
        self.assertEqual(b.state, State.IDLE)

    def test_ack_timeout_latches_fault(self):
        b = Bridge(ack_timeout=2)
        b.step(Snapshot(0, mission_request=True, plc_ready=True, permissive_ok=True))
        b.step(Snapshot(3, plc_ready=True, permissive_ok=True))
        self.assertEqual(b.state, State.FAULT)
        self.assertIn("timeout", b.fault_reason)

    def test_permissive_drop_latches_fault(self):
        b = Bridge()
        b.step(Snapshot(0, mission_request=True, plc_ready=True, permissive_ok=True))
        b.step(Snapshot(1, permissive_ok=False))
        self.assertEqual(b.state, State.FAULT)

    def test_fault_is_latched(self):
        b = Bridge()
        b.step(Snapshot(0, heartbeat_ok=False))
        b.step(Snapshot(1, mission_request=True, plc_ready=True, permissive_ok=True))
        self.assertEqual(b.state, State.FAULT)
        self.assertEqual(len(b.events), 1)

    def test_example_scenario(self):
        data = {
            "mission_id": "test",
            "config": {"ack_timeout": 3},
            "trace": [
                {"tick": 0, "mission_request": True, "plc_ready": True, "permissive_ok": True},
                {"tick": 1, "ack": True, "plc_ready": True, "permissive_ok": True},
                {"tick": 2, "motion_enable": True, "plc_ready": True, "permissive_ok": True},
                {"tick": 3, "mission_complete": True, "motion_enable": True,
                 "plc_ready": True, "permissive_ok": True}
            ]
        }
        self.assertEqual(run_scenario(data)["state"], "COMPLETED")


if __name__ == "__main__":
    unittest.main()
