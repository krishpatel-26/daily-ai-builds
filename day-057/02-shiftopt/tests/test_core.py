import unittest
from shiftopt.core import Job,scenario,schedule,benchmark,report
class Tests(unittest.TestCase):
 def test_deterministic(self):self.assertEqual(scenario(8),scenario(8))
 def test_bad_count(self):
  with self.assertRaises(ValueError):scenario(count=0)
 def test_no_outages(self):
  r=schedule([Job('A',2,4,10,1)],[.1]*96,set());self.assertEqual(r['completed'],1)
 def test_outage(self):
  r=schedule([Job('A',2,4,10,1)],[.1]*96,{0,1});self.assertEqual(r['finish_times']['A'],4)
 def test_energy_nonnegative(self):self.assertGreater(schedule(*scenario())['energy_kwh'],0)
 def test_runlength(self):self.assertEqual(len(schedule(*scenario())['schedule']),96)
 def test_unknown_policy(self):
  with self.assertRaises(ValueError):schedule(*scenario(),policy='magic')
 def test_conservation(self):
  r=schedule(*scenario());self.assertEqual(r['completed']+r['incomplete'],r['orders'])
 def test_benchmark(self):self.assertEqual(len(benchmark(range(2))),3)
 def test_report(self):self.assertEqual(len(report()['strategies']),3)
