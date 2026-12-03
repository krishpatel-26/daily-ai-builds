import unittest
from voltfleet.core import EV,scenario,simulate,benchmark,report
class Tests(unittest.TestCase):
 def test_seed(self):self.assertEqual(scenario(7),scenario(7))
 def test_fleet(self):self.assertEqual(len(scenario()[0]),12)
 def test_bad_size(self):
  with self.assertRaises(ValueError):scenario(size=0)
 def test_repeat(self):
  v,p=scenario();self.assertEqual(simulate(v,p),simulate(v,p))
 def test_conservation(self):
  r=simulate(*scenario());self.assertAlmostEqual(r['requested_kwh'],r['delivered_kwh']+r['unmet_kwh'],places=2)
 def test_feeder_limit(self):self.assertTrue(all(x['kw']<=65 for x in simulate(*scenario())['trace']))
 def test_connectors(self):self.assertTrue(all(len(x['cars'])<=4 for x in simulate(*scenario())['trace']))
 def test_unknown_policy(self):
  with self.assertRaises(ValueError):simulate(*scenario(),policy='unsafe')
 def test_complete_small(self):self.assertEqual(simulate([EV('EV-01',50,.2,.4,4,22,1)],[.1]*24)['ready'],1)
 def test_benchmark(self):self.assertEqual(len(benchmark(range(2))),3)
 def test_benchmark_empty(self):
  with self.assertRaises(ValueError):benchmark([])
 def test_report(self):self.assertEqual(len(report()['results']),3)