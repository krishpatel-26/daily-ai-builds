"""Write and read a real SQLite3 ROS 2 bag containing synthetic poses."""
import math
import tempfile
import unittest
import csv
from pathlib import Path
import numpy as np
from rosbags.rosbag2 import Writer
from rosbags.typesys import Stores, get_typestore
from bag_to_csv import export, Track, convert, motion

topics = ['/wheel/odom', '/odom_rf2o', '/imu/data']


def fixture(path):
    store = get_typestore(Stores.ROS2_HUMBLE)
    T = store.types
    Q = T['geometry_msgs/msg/Quaternion']
    V = T['geometry_msgs/msg/Vector3']
    P = T['geometry_msgs/msg/Point']
    z = V(0., 0., 0.)
    q = Q(0., 0., 0., 1.)
    tw = T['geometry_msgs/msg/TwistWithCovariance'](T['geometry_msgs/msg/Twist'](z,z), np.zeros(36))
    types = ['nav_msgs/msg/Odometry']*2 + ['sensor_msgs/msg/Imu']
    with Writer(path, version=9) as writer:
        conns = [writer.add_connection(t, k, typestore=store) for t,k in zip(topics, types)]
        for i in range(261):
            t = 5000000000 + 25000000*i
            stamp = T['builtin_interfaces/msg/Time'](*divmod(t, 10**9))
            for j, conn in enumerate(conns):
                header = T['std_msgs/msg/Header'](stamp, 'imu_link' if j==2 else 'odom')
                if j == 2:
                    msg = T[types[j]](header,q,np.zeros(9),V(0.,0.,.1),np.zeros(9),z,np.zeros(9))
                else:
                    if i % (4 if j == 0 else 2):
                        continue
                    p = T['geometry_msgs/msg/Pose'](P(i*.01,0.,0.),q)
                    pc = T['geometry_msgs/msg/PoseWithCovariance'](p,np.zeros(36))
                    msg = T[types[j]](header,'base_link',pc,tw)
                writer.write(conn,t,store.serialize_cdr(msg,types[j]))


class TestBag(unittest.TestCase):
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as folder:
            bag, out = Path(folder)/'drive', Path(folder)/'log.csv'
            fixture(bag)
            self.assertEqual(export(bag, topics, out),65)
            with out.open() as f:
                rows=list(csv.DictReader(f))
            self.assertTrue(all(abs(float(r['wheel_m'])-.04)<1e-8 and
                                abs(float(r['scan_m'])-.04)<1e-8 and
                                abs(float(r['imu_rad'])-.01)<1e-8 for r in rows))
            with self.assertRaises(FileExistsError):
                export(bag, topics, out)
            with self.assertRaises(ValueError):
                export(bag, [*topics[:2],'/missing'],out)
    def test_wrap_and_reverse(self):
        v=Track([(0,0,0,math.pi-.1),(100000000,.3,0,-math.pi+.1)])
        self.assertAlmostEqual(v.at(50000000)[2],math.pi)
        d,a=motion(v,0,100000000)
        self.assertAlmostEqual(a,.2)
        self.assertAlmostEqual(d,-.3)
    def test_integral(self):
        v=Track([(0,0),(50000000,1),(100000000,0)])
        self.assertAlmostEqual(v.angle(0,100000000),.05)
    def test_bad_clocks(self):
        for t in (0,-1,200000001):
            with self.assertRaises(ValueError):Track([(0,0),(t,1)])
    def test_overlap(self):
        with self.assertRaises(ValueError):list(convert([[(0,1),(10000,2)]]*3))


if __name__=='__main__':
    unittest.main()
