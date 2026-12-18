"""Run both Day 070 engines directly, without starting the web server."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from visiongauge.engine import fit,dimension
from faulttrace.engine import analyze
cal=json.loads((ROOT/'samples/calibration.json').read_text())
events=json.loads((ROOT/'samples/events.json').read_text())
a=fit(cal)
print('VISION CALIBRATION',json.dumps(a,indent=2))
print('MEASUREMENT',json.dumps(dimension(a['parameters'],[100,100],[300,100],20,.25),indent=2))
print('FAULT TRIAGE',json.dumps(analyze(events),indent=2))
