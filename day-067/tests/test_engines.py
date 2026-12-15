import unittest
from gripcheck.engine import Payload,evaluate,sweep
from revisionradar.engine import compare,numeric_delta,check_sources
class GripTests(unittest.TestCase):
 def test_mass(self):self.assertEqual(evaluate(Payload(2,1))['combined_mass_kg'],3)
 def test_design_limit(self):self.assertEqual(evaluate(Payload(2,1,robot_rated_payload_kg=6))['design_payload_limit_kg'],4.8)
 def test_overload(self):self.assertFalse(evaluate(Payload(5,2))['payload_screen_pass'])
 def test_margin(self):self.assertEqual(evaluate(Payload(2,1))['design_margin_kg'],1.8)
 def test_moment(self):self.assertGreater(evaluate(Payload(2,1,offset_x_m=.2))['static_gravity_moment_nm'],0)
 def test_limit(self):self.assertFalse(evaluate(Payload(2,1,offset_x_m=.5,wrist_moment_limit_nm=1))['moment_screen_pass'])
 def test_missing_limit(self):self.assertIsNone(evaluate(Payload(2,1))['moment_screen_pass'])
 def test_sweep(self):self.assertEqual(len(sweep(Payload(2,1),[1,2,3])),3)
 def test_negative_mass(self):
  with self.assertRaises(ValueError):evaluate(Payload(-1,2))
 def test_zero_capacity(self):
  with self.assertRaises(ValueError):evaluate(Payload(1,1,robot_rated_payload_kg=0))
 def test_fraction(self):
  with self.assertRaises(ValueError):evaluate(Payload(1,1,working_load_fraction=2))
 def test_nan(self):
  with self.assertRaises(ValueError):evaluate(Payload(float('nan'),1))
 def test_sweep_negative(self):
  with self.assertRaises(ValueError):sweep(Payload(2,1),[-1])
class RevisionTests(unittest.TestCase):
 def test_equal(self):self.assertEqual(compare([{'key':'A','value':'1'}],[{'key':'A','value':'1'}])['counts']['UNCHANGED'],1)
 def test_change(self):self.assertEqual(compare([{'key':'A','value':'1'}],[{'key':'A','value':'2'}])['counts']['CHANGED'],1)
 def test_added(self):self.assertEqual(compare([],[{'key':'A','value':'1'}])['counts']['ADDED'],1)
 def test_removed(self):self.assertEqual(compare([{'key':'A','value':'1'}],[])['counts']['REMOVED'],1)
 def test_ambiguous(self):self.assertEqual(compare([{'key':'A','value':'1'},{'key':'A','value':'2'}],[])['counts']['AMBIGUOUS_DUPLICATES'],1)
 def test_whitespace(self):self.assertEqual(compare([{'key':'A','value':'  HELLO '}],[{'key':'A','value':'hello'}])['counts']['UNCHANGED'],1)
 def test_bad_key(self):
  with self.assertRaises(ValueError):compare([{'key':'','value':1}],[])
 def test_numeric(self):self.assertEqual(numeric_delta('10','12')['difference'],'2')
 def test_zero_denominator(self):self.assertIsNone(numeric_delta('0','2')['percentage_change'])
 def test_non_numeric(self):self.assertFalse(numeric_delta('10 mm','12 mm')['comparable'])
 def test_uncited(self):self.assertEqual(check_sources([{'key':'A','source':''}])['uncited_keys'],['A'])
 def test_cited(self):self.assertTrue(check_sources([{'key':'A','source':'p1'}])['complete'])
if __name__=='__main__':unittest.main()
