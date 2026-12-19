import unittest
from shiftflow.engine import Shift,evaluate,plan,compare,savings_per_day
from sensorvote.engine import Reading,evaluate as sense,batch
class ShiftTests(unittest.TestCase):
 def setUp(self): self.s=Shift('A',480,30,30,85,.98)
 def test_run_time(self):self.assertEqual(evaluate(self.s)['production_minutes'],420)
 def test_cycles(self):self.assertEqual(evaluate(self.s)['cycles'],296)
 def test_good(self):self.assertEqual(evaluate(self.s)['good_parts'],290)
 def test_quality(self):self.assertLessEqual(evaluate(self.s)['quality'],1)
 def test_three_shifts(self):self.assertEqual(plan([Shift(str(i)) for i in range(3)])['total_cycles'],888)
 def test_comparison(self):self.assertEqual(len(compare(self.s)),3)
 def test_monotonic_good(self):
  r=compare(self.s);self.assertLess(r[0]['total_good_parts'],r[2]['total_good_parts'])
 def test_duplicate(self):
  with self.assertRaises(ValueError):plan([self.s,self.s])
 def test_more_than_three(self):
  with self.assertRaises(ValueError):plan([Shift(str(i)) for i in range(4)])
 def test_invalid_duration(self):
  with self.assertRaises(ValueError):evaluate(Shift('A',0))
 def test_overbooked(self):
  with self.assertRaises(ValueError):evaluate(Shift('A',480,300,300))
 def test_bad_yield(self):
  with self.assertRaises(ValueError):evaluate(Shift('A',yield_fraction=1.1))
 def test_savings(self):self.assertEqual(savings_per_day(360,10)['saved_hours'],1.0)
 def test_bad_savings(self):
  with self.assertRaises(ValueError):savings_per_day(-1,10)
class SensorTests(unittest.TestCase):
 def setUp(self):
  self.a=Reading('A',True,True,9.8,'log1')
  self.b=Reading('B',True,True,9.9,'log2')
 def test_consistent_true(self):self.assertIs(sense([self.a,self.b],10)['decision'],True)
 def test_disagreement(self):
  r=sense([self.a,Reading('B',False,True,9.9,'log2')],10)
  self.assertTrue(r['review_required'])
 def test_stale(self):
  r=sense([self.a,Reading('B',True,True,5,'log2')],10)
  self.assertEqual(r['issues'][0]['flags'],['STALE'])
 def test_unknown(self):self.assertIsNone(sense([self.a,Reading('B',None,True,9.9,'log2')],10)['decision'])
 def test_unhealthy(self):self.assertTrue(sense([self.a,Reading('B',True,False,9.9,'log2')],10)['review_required'])
 def test_future_timestamp(self):
  self.assertIn('FUTURE_TIMESTAMP',sense([self.a,Reading('B',True,True,11,'log2')],10)['issues'][0]['flags'])
 def test_missing_source(self):self.assertTrue(sense([self.a,Reading('B',True,True,9.9,'')],10)['review_required'])
 def test_majority(self):
  c=Reading('C',True,True,9.9,'log3')
  self.assertIs(sense([self.a,self.b,c],10,policy='majority')['decision'],True)
 def test_tie(self):self.assertIsNone(sense([self.a,Reading('B',False,True,9.9,'log2')],10,policy='majority')['decision'])
 def test_duplicate_names(self):
  with self.assertRaises(ValueError):sense([self.a,self.a],10)
 def test_bad_policy(self):
  with self.assertRaises(ValueError):sense([self.a,self.b],10,policy='unsafe')
 def test_bad_age(self):
  with self.assertRaises(ValueError):sense([self.a,self.b],10,max_age_s=0)
 def test_batch(self):self.assertEqual(batch([{'readings':[self.a.__dict__,self.b.__dict__],'now_s':10}])['samples'],1)
 def test_no_devices(self):
  with self.assertRaises(ValueError):sense([],10)
if __name__=='__main__':unittest.main()
