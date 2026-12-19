"""Display results from both engines without starting the HTTP server."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from shiftflow.engine import Shift,compare
from sensorvote.engine import Reading,evaluate
shift=json.loads((ROOT/'samples/shift.json').read_text())
sensor=json.loads((ROOT/'samples/readings.json').read_text())
print('SHIFT PLAN')
print(json.dumps(compare(Shift(**shift)),indent=2))
print('SENSOR QUALITY')
print(json.dumps(evaluate([Reading(**r) for r in sensor['readings']],sensor['now_s'],sensor['max_age_s'],sensor['policy']),indent=2))
