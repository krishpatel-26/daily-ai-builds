import unittest
from math import hypot
from armforge.kinematics import forward,inverse
from armforge.collision import collides,segment_distance
from armforge.planner import astar,plan,valid_edge
from armforge.experiment import BASE,OBSTACLES,run,benchmark
class Tests(unittest.TestCase):
 def test_ik_roundtrip(self):
  for target in ((1.2,.5),(.3,1.2),(-.4,1.0)):
   for joints in inverse(target):
    tip=forward(joints)[1];self.assertLess(hypot(tip[0]-target[0],tip[1]-target[1]),1e-7)
 def test_unreachable(self):self.assertEqual(inverse((3,0)),[])
 def test_segment(self):self.assertAlmostEqual(segment_distance((0,0),(2,0),(1,1)),1)
 def test_obstacle(self):self.assertTrue(collides((0,0),[(.8,0,.15)]))
 def test_straight_no_obstacles(self):self.assertTrue(astar((1,1),(1,1),[]))
 def test_end_safe(self):
  p=plan(BASE,(1.1,.4),OBSTACLES)
  self.assertTrue(p and all(valid_edge(a,b,OBSTACLES) for a,b in zip(p,p[1:])))
 def test_seeded(self):self.assertEqual(run(6),run(6))
 def test_benchmark(self):self.assertEqual(benchmark(range(2))['attempts'],10)
 def test_invalid_radius(self):
  with self.assertRaises(ValueError):collides((0,0),[(1,1,-.2)])
 def test_no_unreachable_route(self):self.assertIsNone(plan(BASE,(4,4),OBSTACLES))
