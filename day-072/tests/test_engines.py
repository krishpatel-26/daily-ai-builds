import unittest
from amrmission.engine import Mission,evaluate,compare
from interlockproof.engine import inspect,audit_mapping
class AMRTests(unittest.TestCase):
 def setUp(self):self.m=Mission('AMR-001',[[0,0],[3,4],[3,8]])
 def test_distance(self):self.assertEqual(evaluate(self.m)['distance_m'],9)
 def test_travel(self):self.assertEqual(evaluate(self.m)['travel_seconds'],9)
 def test_dwell(self):self.assertEqual(evaluate(self.m)['total_seconds'],39)
 def test_energy(self):self.assertGreater(evaluate(self.m)['energy_wh'],1)
 def test_feasible(self):self.assertTrue(evaluate(self.m)['feasible_in_simplified_model'])
 def test_payload(self):self.assertIn('PAYLOAD_EXCEEDED',evaluate(Mission('x',[[0,0],[1,0]],payload_kg=101))['flags'])
 def test_speed(self):self.assertIn('SPEED_ABOVE_7_KMH_DESIGN_REFERENCE',evaluate(Mission('x',[[0,0],[1,0]],speed_mps=2))['flags'])
 def test_battery(self):self.assertIn('BATTERY_RESERVE_VIOLATION',evaluate(Mission('x',[[0,0],[100,0]],battery_wh=1))['flags'])
 def test_zero_speed(self):
  with self.assertRaises(ValueError):evaluate(Mission('x',[[0,0],[1,0]],speed_mps=0))
 def test_short_path(self):
  with self.assertRaises(ValueError):evaluate(Mission('x',[[0,0]]))
 def test_invalid_waypoint(self):
  with self.assertRaises(ValueError):evaluate(Mission('x',[[0,0],[float('nan'),2]]))
 def test_sweep(self):self.assertEqual(len(compare(self.m,[.5,1,1.5])),3)
 def test_empty_sweep(self):
  with self.assertRaises(ValueError):compare(self.m,[])
 def test_negative_payload(self):
  with self.assertRaises(ValueError):evaluate(Mission('x',[[0,0],[1,0]],payload_kg=-1))
class InterlockTests(unittest.TestCase):
 def test_empty(self):self.assertTrue(inspect([])['passes_selected_process_rules'])
 def test_unclamp_block(self):self.assertEqual(inspect([{'time_s':0,'signal':'unclamp_request','value':True}])['issues'][0]['code'],'UNCLAMP_PRECONDITION_FAILED')
 def test_start_block(self):self.assertEqual(inspect([{'time_s':0,'signal':'cycle_start_request','value':True}])['issues'][0]['code'],'START_PRECONDITION_FAILED')
 def test_unclamp_pass(self):
  names=['machine_cycle_done','spindle_stopped','door_open','grip_confirmed','unclamp_request']
  self.assertTrue(inspect([{'time_s':i,'signal':s,'value':True} for i,s in enumerate(names)])['passes_selected_process_rules'])
 def test_start_pass(self):
  names=['robot_clear','chuck_released','cycle_start_request']
  self.assertTrue(inspect([{'time_s':i,'signal':s,'value':True} for i,s in enumerate(names)])['passes_selected_process_rules'])
 def test_order(self):self.assertEqual(inspect([{'time_s':2,'signal':'a','value':True},{'time_s':1,'signal':'b','value':True}])['issues'][0]['code'],'OUT_OF_ORDER')
 def test_gap(self):self.assertEqual(inspect([{'time_s':0,'signal':'a','value':True},{'time_s':20,'signal':'b','value':True}])['issues'][0]['code'],'TIMING_GAP')
 def test_malformed(self):self.assertEqual(inspect([{'time_s':0,'signal':'a','value':1}])['issues'][0]['code'],'MALFORMED_EVENT')
 def test_mapping_empty(self):self.assertFalse(audit_mapping([])['requires_review'])
 def test_mapping_duplicate(self):
  rows=[{'signal':'a','address':'DI01','source':'r1'},{'signal':'a','address':'DI02','source':'r2'}]
  self.assertIn('DUPLICATE_SIGNAL',[x['code'] for x in audit_mapping(rows)['issues']])
 def test_mapping_address(self):
  rows=[{'signal':'a','address':'DI01','source':'r1'},{'signal':'b','address':'DI01','source':'r2'}]
  self.assertIn('DUPLICATE_ADDRESS',[x['code'] for x in audit_mapping(rows)['issues']])
 def test_mapping_source(self):self.assertIn('MISSING_PROVENANCE',[x['code'] for x in audit_mapping([{'signal':'a','address':'a'}])['issues']])
 def test_invalid_gap(self):
  with self.assertRaises(ValueError):inspect([],0)
if __name__=='__main__':unittest.main()
