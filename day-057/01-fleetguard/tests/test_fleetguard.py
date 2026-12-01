import unittest
from fleetguard import score,alert
class Tests(unittest.TestCase):
    def test_normal(self):
        self.assertFalse(alert([19,20,21],20))
    def test_spike(self):
        self.assertTrue(alert([19,20,21],40))
    def test_constant(self):
        self.assertEqual(score([20]*5,20),0)
    def test_empty(self):
        with self.assertRaises(ValueError): score([],20)
