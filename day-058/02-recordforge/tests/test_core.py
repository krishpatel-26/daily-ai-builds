import unittest
from recordforge.core import *
class Tests(unittest.TestCase):
 def test_dataset(self):
  m,rows=sample();self.assertEqual(len(m),650);self.assertGreater(len(rows),2000)
 def test_deterministic(self):self.assertEqual(sample(7),sample(7))
 def test_bad_count(self):
  with self.assertRaises(ValueError):sample(count=5)
 def test_flags_duplicate(self):self.assertIn('DUPLICATE_MARK',{e['type'] for e in reconcile(*sample())['issues']})
 def test_flags_bad_course(self):self.assertIn('INVALID_SUBJECT',{e['type'] for e in reconcile(*sample())['issues']})
 def test_flags_unknown_student(self):self.assertIn('UNKNOWN_STUDENT',{e['type'] for e in reconcile(*sample())['issues']})
 def test_flags_bad_mark(self):self.assertIn('INVALID_MARK',{e['type'] for e in reconcile(*sample())['issues']})
 def test_record_conservation(self):
  r=reconcile(*sample());self.assertEqual(r['metrics']['complete_students']+r['metrics']['students_requiring_review'],r['metrics']['students'])
 def test_duplicate_removed(self):
  m,rows=sample();key=(rows[0]['student_id'],rows[0]['subject']);rows=[{'student_id':m[0]['student_id'],'subject':'AI101','marks':'76','source':'a'},{'student_id':m[0]['student_id'],'subject':'AI101','marks':'93','source':'b'}]
  r=reconcile(m,rows);self.assertNotIn((m[0]['student_id'],'AI101'),r['accepted'])
 def test_invalid_grade(self):
  with self.assertRaises(ValueError):reconcile(*sample(),pass_mark=130)
 def test_approval_denied_by_default(self):
  with self.assertRaises(PermissionError):validate_publish(reconcile(*sample()))
 def test_approval_denied_unresolved(self):
  with self.assertRaises(ValueError):validate_publish(reconcile(*sample()),approved=True)
 def test_approval_valid_clean(self):
  master=[{'student_id':'S1','name':'Synthetic Student','programme':'Test'}]
  marks=[{'student_id':'S1','subject':c,'marks':'90','source':'test'} for c in SUBJECTS]
  self.assertTrue(validate_publish(reconcile(master,marks),approved=True))
 def test_csv_parse(self):self.assertEqual(len(parse_csv('student_id,subject,marks\nS1,AI101,95',['student_id','subject','marks'])),1)
 def test_csv_required_headers(self):
  with self.assertRaises(ValueError):parse_csv('id,score\n1,20',['student_id'])
 def test_exports(self):
  r=reconcile(*sample())
  for f in (preview_export,exception_export,raw_export):self.assertGreater(len(f(r)),100)
 def test_report(self):self.assertEqual(report()['sample']['student_count'],650)
if __name__=='__main__':unittest.main()
