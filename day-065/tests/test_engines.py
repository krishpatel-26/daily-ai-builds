import unittest
from cycletwin.engine import Station, evaluate, compare, handshake
from proofledger.engine import audit, claim_verdict

class CycleTests(unittest.TestCase):
    def setUp(self): self.s=Station('CNC',55,30,100,2,150)
    def test_cycle(self): self.assertEqual(evaluate(self.s)['cycle_s'],85)
    def test_elapsed(self): self.assertEqual(evaluate(self.s)['elapsed_s'],8650)
    def test_good(self): self.assertEqual(evaluate(self.s)['good_parts'],98)
    def test_util(self): self.assertTrue(0<evaluate(self.s)['machining_utilization']<1)
    def test_time(self): self.assertEqual(evaluate(self.s)['unproductive_time_s'],3150)
    def test_zero_cycles(self): self.assertEqual(evaluate(Station('X',50,10,0))['good_parts_per_hour'],0)
    def test_invalid_time(self):
        with self.assertRaises(ValueError): evaluate(Station('X',0,10))
    def test_invalid_defects(self):
        with self.assertRaises(ValueError): evaluate(Station('X',5,10,4,5))
    def test_improve(self): self.assertGreater(compare(self.s,20)['additional_good_parts_per_hour'],0)
    def test_bad_target(self):
        with self.assertRaises(ValueError): compare(self.s,-1)
    def test_handshake_pass(self): self.assertTrue(handshake(dict.fromkeys(['cycle_done','spindle_stopped','tool_clear','exchange_position','door_open','outfeed_available','robot_link_fresh'],True))['transfer_permitted_in_simulation'])
    def test_handshake_fail(self): self.assertIn('door_open',handshake({})['missing'])

class ProofTests(unittest.TestCase):
    def setUp(self): self.e=[{'key':'x','value':'10'},{'key':'y','value':'20'}]
    def test_verified(self): self.assertEqual(audit(self.e,[{'key':'x','value':'10','source':'p1'},{'key':'y','value':'20','source':'p2'}])['verified_fields'],2)
    def test_missing(self): self.assertEqual(audit(self.e,[])['findings'][0]['status'],'missing')
    def test_mismatch(self): self.assertEqual(audit(self.e,[{'key':'x','value':'11','source':'p1'}])['findings'][0]['status'],'mismatch')
    def test_uncited(self): self.assertEqual(audit(self.e,[{'key':'x','value':'10','source':''}])['findings'][0]['status'],'uncited')
    def test_duplicate(self): self.assertEqual(audit(self.e,[{'key':'x','value':'10','source':'p1'},{'key':'x','value':'10','source':'p2'}])['findings'][0]['status'],'duplicate')
    def test_unexpected(self): self.assertIn('z',audit(self.e,[{'key':'z','value':1}])['unexpected_keys'])
    def test_case_normalize(self): self.assertEqual(audit([{'key':'x','value':' Test  Value '}],[{'key':'x','value':'test value','source':'p1'}])['verified_fields'],1)
    def test_ambiguous_reference(self):
        with self.assertRaises(ValueError): audit(self.e+[self.e[0]],[])
    def test_zero_reference(self): self.assertEqual(audit([],[])['verified_rate'],1)
    def test_claim_correct(self): self.assertEqual(claim_verdict({'key':'x','value':'10','source_id':'p1'},[{'id':'p1','key':'x','value':'10'}])['verdict'],'verified')
    def test_claim_bad(self): self.assertEqual(claim_verdict({'key':'x','value':'11','source_id':'p1'},[{'id':'p1','key':'x','value':'10'}])['verdict'],'contradicted')
    def test_claim_absent(self): self.assertEqual(claim_verdict({'key':'x','value':'11','source_id':'unknown'},[])['verdict'],'unsupported')
if __name__=='__main__': unittest.main()
