import os, sys, tempfile, unittest
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from weldguard import RobustMonitor, analyze
from cellflow import simulate

class WeldGuardTests(unittest.TestCase):
    def test_engineering_limit_is_critical(self):
        m=RobustMonitor(limits={"current":(80,260)})
        self.assertEqual(m.update(1,{"current":300})[0].severity,"critical")
    def test_nonfinite_ignored(self):
        self.assertEqual(RobustMonitor().update(1,{"x":float("nan")}),[])
    def test_invalid_window(self):
        with self.assertRaises(ValueError): RobustMonitor(window=4,warmup=4)
    def test_csv_analysis(self):
        p=os.path.join(os.path.dirname(__file__),"../examples/weld_telemetry.csv")
        result=analyze(p)
        self.assertEqual(result["rows"],14)
        self.assertGreater(result["event_count"],0)

class CellFlowTests(unittest.TestCase):
    def test_bottleneck_and_capacity(self):
        r=simulate({"units":100,"shift_seconds":3600,"stations":[
            {"name":"A","cycle_seconds":10},{"name":"B","cycle_seconds":20}]})
        self.assertEqual(r["bottleneck"],"B")
        self.assertEqual(r["theoretical_capacity_units"],180)
        self.assertEqual(r["planned_units"],100)
    def test_downtime_reduces_capacity(self):
        base={"units":1000,"shift_seconds":1000,"stations":[{"name":"A","cycle_seconds":10}]}
        a=simulate(base); base["stations"][0]["downtime_fraction"]=0.5
        b=simulate(base)
        self.assertLess(b["theoretical_capacity_units"],a["theoretical_capacity_units"])
    def test_invalid_station(self):
        with self.assertRaises(ValueError):
            simulate({"units":1,"shift_seconds":100,"stations":[{"name":"A","cycle_seconds":0}]})
if __name__=="__main__": unittest.main()
