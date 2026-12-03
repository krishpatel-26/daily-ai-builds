import unittest
from fusionguard.core import simulate_sensors,Kalman1D,evaluate,benchmark,report
class Tests(unittest.TestCase):
 def test_determinism(self):self.assertEqual(simulate_sensors(3),simulate_sensors(3))
 def test_length(self):self.assertEqual(len(simulate_sensors()),240)
 def test_bad_steps(self):
  with self.assertRaises(ValueError):simulate_sensors(steps=0)
 def test_missing(self):self.assertTrue(any(r['gps'] is None for r in simulate_sensors()))
 def test_gps_outlier(self):
  k=Kalman1D();self.assertFalse(k.update(100,is_gps=True));self.assertEqual(k.rejected,1)
 def test_ungated_accept(self):self.assertTrue(Kalman1D(gate=False).update(100,is_gps=True))
 def test_covariance(self):
  k=Kalman1D()
  for _ in range(40):k.predict(.1,.2);k.update(2.1)
  self.assertGreater(k.p00,0);self.assertGreater(k.p11,0)
 def test_rejected_count(self):self.assertGreater(evaluate(simulate_sensors())['rejected_gps'],0)
 def test_no_gate_zero_rejects(self):self.assertEqual(evaluate(simulate_sensors(),False)['rejected_gps'],0)
 def test_trace(self):self.assertEqual(len(evaluate(simulate_sensors())['trace']),240)
 def test_benchmark(self):self.assertEqual(len(benchmark(range(2))),3)
 def test_empty_bench(self):
  with self.assertRaises(ValueError):benchmark([])
 def test_report(self):self.assertIn('benchmark',report())