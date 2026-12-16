"""Local HTTP smoke test: run app.py first."""
import json
from urllib.request import Request,urlopen
BASE='http://127.0.0.1:4268'
def call(path,body=None):
 req=Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,
   headers={'Content-Type':'application/json'})
 with urlopen(req,timeout=8) as response:
  assert response.status==200
  return response.read()
assert b'BufferSim' in call('/')
assert json.loads(call('/api/health'))['status']=='ok'
demo=json.loads(call('/api/demo'))
assert demo['simulation']['parts_completed']==30
assert json.loads(call('/api/convert',{'value':500,'from_unit':'mm','to_unit':'m'}))['converted']=='0.5'
assert json.loads(call('/api/simulate',demo['line']))['parts_completed']==30
print('5/5 HTTP checks passed')
