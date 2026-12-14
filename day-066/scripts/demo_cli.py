"""Show the two example engine outputs without starting the HTTP server."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from queuepilot.engine import Job,compare
from citationguard.engine import audit
jobs=json.loads((ROOT/'samples/jobs.json').read_text())
e=json.loads((ROOT/'samples/passages.json').read_text())
print('QUEUEPILOT')
print(json.dumps(compare([Job(**{**j,'requires':tuple(j.get('requires',[]))}) for j in jobs]),indent=2))
print('CITATIONGUARD')
print(json.dumps(audit(e['question'],e['answer'],e['passages']),indent=2))
