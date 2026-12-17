import unittest
from variantsafe.engine import Observation,assess,evaluate_batch
from signalmap.engine import Signal,validate_map,audit_trace
class VariantTests(unittest.TestCase):
 def test_ev_consistent(self):self.assertTrue(assess(Observation('EV',False,True,True))['allowed_in_simulation'])
 def test_bracket_mismatch(self):self.assertIn('SWITCH_SENSOR_DISAGREEMENT',assess(Observation('EV',True,True,True))['issues'])
 def test_non_ev_consistent(self):self.assertEqual(assess(Observation('NON_EV',True,True,True))['decision'],'CONSISTENT')
 def test_unguarded_bracket(self):self.assertIn('BRACKET_IN_EV_MODE',assess(Observation('EV',True,True,True),'ev_guard')['issues'])
 def test_bad_sensor(self):self.assertIn('SENSOR_UNHEALTHY',assess(Observation('EV',False,False,True))['issues'])
 def test_no_part(self):self.assertIn('NO_PART_PRESENT',assess(Observation('EV',False,True,False))['issues'])
 def test_unknown_variant(self):self.assertIn('UNKNOWN_VARIANT',assess(Observation('EV',None,True,True))['issues'])
 def test_low_confidence(self):self.assertIn('LOW_CONFIDENCE',assess(Observation('EV',False,True,True,.7))['issues'])
 def test_auto_not_authorized(self):self.assertEqual(assess(Observation('EV',True,True,True),'auto_proposal')['decision'],'REVIEW_REQUIRED')
 def test_invalid_mode(self):
  with self.assertRaises(ValueError):assess(Observation('UNKNOWN',True,True,True))
 def test_invalid_policy(self):
  with self.assertRaises(ValueError):assess(Observation('EV',True,True,True),'unsafe')
 def test_batch(self):self.assertEqual(evaluate_batch([Observation('EV',False,True,True)])['total'],1)
class SignalTests(unittest.TestCase):
 def setUp(self):
  self.signals=[Signal(k,'PLC_TO_ROBOT',f'DI{i}',source='test') for i,k in enumerate(sorted(('cycle_done','spindle_stopped','tool_clear','robot_clear','door_open','part_gripped','machine_ready')))]
 def test_valid_map(self):self.assertFalse(validate_map(self.signals)['review_required'])
 def test_missing_required(self):self.assertIn('cycle_done',validate_map(self.signals[1:])['missing_required'] if self.signals[0].name=='cycle_done' else validate_map([s for s in self.signals if s.name!='cycle_done'])['missing_required'])
 def test_duplicate_name(self):self.assertIn('DUPLICATE_NAME',[x['problem'] for x in validate_map(self.signals+self.signals[0:1])['issues']])
 def test_duplicate_address(self):self.assertIn('DUPLICATE_ADDRESS',[x['problem'] for x in validate_map(self.signals+[Signal('extra','INTERNAL',self.signals[0].address,source='test')])['issues']])
 def test_bad_direction(self):self.assertIn('INVALID_DIRECTION',[x['problem'] for x in validate_map([Signal('extra','bad','a',source='test')])['issues']])
 def test_uncited(self):self.assertIn('UNCITED_SIGNAL',[x['problem'] for x in validate_map([Signal('extra','INTERNAL','x')])['issues']])
 def test_empty_trace(self):self.assertTrue(audit_trace([])['passes_process_rules'])
 def test_unclamp_missing(self):self.assertIn('UNCLAMP_PRECONDITIONS_MISSING',[x['issue'] for x in audit_trace([{'time_s':0,'signal':'unclamp_request','value':True}])['issues']])
 def test_start_missing(self):self.assertIn('START_PRECONDITIONS_MISSING',[x['issue'] for x in audit_trace([{'time_s':0,'signal':'cycle_start_request','value':True}])['issues']])
 def test_bad_order(self):self.assertIn('TIME_ORDER_VIOLATION',[x['issue'] for x in audit_trace([{'time_s':2,'signal':'x','value':True},{'time_s':1,'signal':'y','value':False}])['issues']])
 def test_malformed(self):self.assertIn('MALFORMED_EVENT',[x['issue'] for x in audit_trace([{}])['issues']])
 def test_bool(self):self.assertIn('NON_BOOLEAN_STATE',[x['issue'] for x in audit_trace([{'time_s':0,'signal':'x','value':1}])['issues']])
if __name__=='__main__':unittest.main()
