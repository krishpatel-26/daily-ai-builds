"""Execute both engines without the browser or HTTP server."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from gripcheck.engine import Payload,evaluate
from revisionradar.engine import compare
load=json.loads((root/'samples/load.json').read_text())
rev=json.loads((root/'samples/revisions.json').read_text())
print('GRIPCHECK:',json.dumps(evaluate(Payload(**load)),indent=2))
print('REVISIONRADAR:',json.dumps(compare(rev['old'],rev['new']),indent=2))
