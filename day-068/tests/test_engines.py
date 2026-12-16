import unittest
from buffersim.engine import Line,simulate,compare
from unitguard.engine import convert,reconcile
class BufferTests(unittest.TestCase):
 def test_part_count(self):self.assertEqual(simulate(Line(arrivals=10))['parts_completed'],10)
 def test_empty(self):self.assertEqual(simulate(Line(arrivals=0))['elapsed_s'],0)
 def test_events(self):self.assertEqual(len(simulate(Line(arrivals=3))['events']),3)
 def test_completion_order(self):
  events=simulate(Line(arrivals=20))['events'];self.assertEqual([e['completed_s'] for e in events],sorted(e['completed_s'] for e in events))
 def test_arrival_before_completion(self):
  self.assertTrue(all(e['arrival_s']<e['completed_s'] for e in simulate(Line(arrivals=12))['events']))
 def test_zero_capacity(self):self.assertGreaterEqual(simulate(Line(buffer_capacity=0))['upstream_blocked_s'],0)
 def test_nonnegative_blocked(self):self.assertGreaterEqual(simulate(Line())['upstream_blocked_s'],0)
 def test_no_negative_throughput(self):self.assertGreater(simulate(Line())['throughput_parts_h'],0)
 def test_invalid_negative_capacity(self):
  with self.assertRaises(ValueError):simulate(Line(buffer_capacity=-1))
 def test_invalid_time(self):
  with self.assertRaises(ValueError):simulate(Line(downstream_cycle_s=0))
 def test_comparison_count(self):self.assertEqual(len(compare(Line(),[0,1,3])),3)
 def test_single_part(self):self.assertEqual(simulate(Line(arrivals=1))['parts_completed'],1)
 def test_warmup(self):self.assertGreaterEqual(simulate(Line(warmup_s=5))['elapsed_s'],0)
class UnitTests(unittest.TestCase):
 def test_mm_m(self):self.assertEqual(convert('500','mm','m')['converted'],'0.5')
 def test_cm_mm(self):self.assertEqual(convert('50','cm','mm')['converted'],'5E+2')
 def test_bar_mpa(self):self.assertEqual(convert('5','bar','MPa')['converted'],'0.5')
 def test_g_kg(self):self.assertEqual(convert('6000','g','kg')['converted'],'6')
 def test_invalid_dimensions(self):
  with self.assertRaises(ValueError):convert(1,'mm','kg')
 def test_unknown(self):
  with self.assertRaises(ValueError):convert(1,'furlongs','m')
 def test_bad_numeric(self):
  with self.assertRaises(ValueError):convert('nope','mm','m')
 def test_reconcile_match(self):
  a=reconcile([{'key':'x','value':500,'unit':'mm'}],[{'key':'x','value':50,'unit':'cm','source':'p1'}])
  self.assertEqual(a['matched'],1)
 def test_reconcile_mismatch(self):
  a=reconcile([{'key':'x','value':500,'unit':'mm'}],[{'key':'x','value':48,'unit':'cm','source':'p1'}])
  self.assertEqual(a['findings'][0]['status'],'OUT_OF_TOLERANCE')
 def test_reconcile_missing(self):self.assertEqual(reconcile([{'key':'x','value':1,'unit':'mm'}],[])['findings'][0]['status'],'MISSING')
 def test_reconcile_duplicate(self):
  ex=[{'key':'x','value':1,'unit':'mm','source':'p1'}];self.assertEqual(reconcile(ex,ex+ex)['findings'][0]['status'],'DUPLICATE')
 def test_no_source(self):
  a=reconcile([{'key':'x','value':1,'unit':'mm'}],[{'key':'x','value':1,'unit':'mm'}])
  self.assertEqual(a['findings'][0]['status'],'MISSING_CITATION')
 def test_negative_tolerance(self):
  with self.assertRaises(ValueError):reconcile([],[],'-0.1')
 def test_incompatible(self):
  a=reconcile([{'key':'x','value':1,'unit':'kg'}],[{'key':'x','value':1,'unit':'mm','source':'p1'}])
  self.assertEqual(a['findings'][0]['status'],'INCOMPATIBLE_UNIT')
if __name__=='__main__':unittest.main()
