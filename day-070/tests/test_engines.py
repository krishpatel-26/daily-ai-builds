import unittest
from math import isclose
from visiongauge.engine import fit,project,dimension,solve
from faulttrace.engine import analyze,quality,ALARM_CATALOG
class VisionTests(unittest.TestCase):
 def setUp(self):self.points=[{'pixel':[0,0],'world':[10,20]},{'pixel':[100,0],'world':[20,20]},{'pixel':[0,100],'world':[10,30]},{'pixel':[100,100],'world':[20,30]}]
 def test_fit(self):self.assertLess(fit(self.points)['rmse_mm'],1e-4)
 def test_project(self):self.assertEqual(project([.1,0,10,0,.1,20],[100,100]),[20,30])
 def test_measure(self):self.assertTrue(dimension([.1,0,10,0,.1,20],[0,0],[100,0],10,.01)['within_tolerance'])
 def test_out_of_tolerance(self):self.assertFalse(dimension([.1,0,10,0,.1,20],[0,0],[100,0],11,.01)['within_tolerance'])
 def test_residuals(self):self.assertEqual(len(fit(self.points)['residuals_mm']),4)
 def test_too_few(self):
  with self.assertRaises(ValueError):fit(self.points[:2])
 def test_degenerate(self):
  with self.assertRaises(ValueError):fit([{'pixel':[0,0],'world':[0,0]},{'pixel':[1,1],'world':[1,1]},{'pixel':[2,2],'world':[2,2]}])
 def test_bad_params(self):
  with self.assertRaises(ValueError):project([1,2],[0,0])
 def test_negative_tolerance(self):
  with self.assertRaises(ValueError):dimension([.1,0,0,0,.1,0],[0,0],[1,0],1,-.1)
 def test_nonfinite(self):
  with self.assertRaises(ValueError):fit(self.points+[{'pixel':[float('nan'),0],'world':[0,0]}])
 def test_affine_skew(self):
  p=[{'pixel':[u,v],'world':[2*u+v+3,-u+2*v+7]} for u,v in [(0,0),(1,0),(0,1),(3,4)]]
  self.assertLess(fit(p)['rmse_mm'],1e-5)
 def test_calibration_count(self):self.assertEqual(fit(self.points)['points'],4)
class AlarmTests(unittest.TestCase):
 def test_empty(self):self.assertEqual(analyze([])['incidents'],[])
 def test_group(self):self.assertEqual(len(analyze([{'time_s':0,'code':'GRIP_LOST','source':'a'},{'time_s':3,'code':'GRIP_LOST','source':'b'}])['incidents']),1)
 def test_separation(self):self.assertEqual(len(analyze([{'time_s':0,'code':'GRIP_LOST','source':'a'},{'time_s':40,'code':'DOOR_TIMEOUT','source':'b'}])['incidents']),2)
 def test_repeat(self):self.assertEqual(analyze([{'time_s':0,'code':'GRIP_LOST','source':'a'},{'time_s':1,'code':'GRIP_LOST','source':'b'}])['alarm_counts']['GRIP_LOST'],2)
 def test_unknown(self):self.assertEqual(analyze([{'time_s':0,'code':'NEW','source':'a'}])['issues'][0]['issue'],'UNKNOWN_ALARM_CODE')
 def test_no_source(self):self.assertEqual(analyze([{'time_s':0,'code':'GRIP_LOST','source':''}])['issues'][0]['issue'],'MISSING_EVIDENCE_SOURCE')
 def test_bad_time(self):self.assertEqual(analyze([{}])['issues'][0]['issue'],'MALFORMED_EVENT')
 def test_order(self):self.assertIn('OUT_OF_ORDER_TIME',[i['issue'] for i in analyze([{'time_s':2,'code':'GRIP_LOST','source':'a'},{'time_s':1,'code':'GRIP_LOST','source':'b'}])['issues']])
 def test_priority(self):self.assertEqual(analyze([{'time_s':0,'code':'CYCLE_OVERRUN','source':'a'},{'time_s':1,'code':'GRIP_LOST','source':'b'}])['incidents'][0]['candidate_causes'][0]['code'],'GRIP_LOST')
 def test_window_invalid(self):
  with self.assertRaises(ValueError):analyze([],0)
 def test_quality(self):self.assertEqual(quality(analyze([{'time_s':0,'code':'DOOR_TIMEOUT','source':'p1'}]))['incidents'],1)
 def test_catalog(self):self.assertIn('AIR_PRESSURE_LOW',ALARM_CATALOG)
if __name__=='__main__':unittest.main()
