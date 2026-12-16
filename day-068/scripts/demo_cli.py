"""Run both models from the command line without a web server."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from buffersim.engine import Line,simulate,compare
from unitguard.engine import reconcile
line=json.loads((ROOT/'samples/line.json').read_text())
fields=json.loads((ROOT/'samples/units.json').read_text())
print('BUFFER SIMULATION')
x=simulate(Line(**line));print(json.dumps({k:v for k,v in x.items() if k!='events'},indent=2))
print('UNIT AUDIT')
print(json.dumps(reconcile(**fields),indent=2))
