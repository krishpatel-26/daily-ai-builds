"""Run both audit engines without the web dashboard."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from variantsafe.engine import Observation,evaluate_batch
from signalmap.engine import Signal,validate_map,audit_trace
variants=json.loads((ROOT/'samples/variants.json').read_text())
signals=json.loads((ROOT/'samples/signals.json').read_text())
trace=json.loads((ROOT/'samples/trace.json').read_text())
print('VARIANT CHECK',json.dumps(evaluate_batch([Observation(**v) for v in variants]),indent=2))
print('SIGNAL MAP',json.dumps(validate_map([Signal(**s) for s in signals]),indent=2))
print('TRACE',json.dumps(audit_trace(trace),indent=2))
