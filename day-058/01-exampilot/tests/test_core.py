import unittest,csv,io
from exampilot.core import *
class Tests(unittest.TestCase):
 def test_synthetic_records(self):self.assertEqual(len(sample()),420)
 def test_seeded(self):self.assertEqual(sample(8),sample(8))
 def test_unique_ids(self):self.assertEqual(len({s.id for s in sample()}),420)
 def test_reject_bad_count(self):
  with self.assertRaises(ValueError):sample(n=3)
 def test_eligible(self):
  s=sample()[0];c=s.courses[0];self.assertEqual(eligible(s,c),s.attendance[c]>=.75)
 def test_bad_threshold(self):
  with self.assertRaises(ValueError):eligible(sample()[0],'AI101',1.3)
 def test_no_violations(self):self.assertEqual(validate(plan()),[])
 def test_room_capacity(self):self.assertTrue(all(x['eligible_students']<=x['capacity'] for x in plan()['schedule']))
 def test_exam_accounting(self):
  p=plan();self.assertEqual(len(p['schedule'])+len(p['unassigned']),len(COURSES))
 def test_busy_faculty(self):
  a=plan()['schedule'];self.assertEqual(len({(x['invigilator'],x['slot']) for x in a}),len(a))
 def test_downloads(self):
  p=plan()
  for kind in ('datesheet','attendance','eligibility','exceptions'):
   content=downloads(p,kind).decode('utf-8-sig');self.assertTrue(content.strip())
 def test_report(self):self.assertEqual(report()['metrics']['timetable_violations'],0)
 def test_duplicate_ids(self):
  s=sample();
  with self.assertRaises(ValueError):plan([s[0],s[0]])
 def test_small_rooms(self):
  p=plan(rooms=(Room('Tiny',1),));self.assertTrue(p['unassigned'])
if __name__=='__main__':unittest.main()
