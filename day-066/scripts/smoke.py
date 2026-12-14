"""Live localhost smoke test: start python app.py, then run python scripts/smoke.py."""
import json
from urllib.request import Request,urlopen
BASE='http://127.0.0.1:4266'
def read(path,body=None):
    headers={'Content-Type':'application/json'}
    req=Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
    with urlopen(req,timeout=5) as response:
        if response.status!=200: raise RuntimeError(f'HTTP {response.status}')
        return response.read()
assert b'QueuePilot' in read('/')
assert json.loads(read('/api/health'))['status']=='ok'
demo=json.loads(read('/api/demo'))
assert demo['queue']['priority']['jobs_completed']==6
sample={'jobs':[{'id':'A','duration':5,'machine':'CNC-3'}]}
assert json.loads(read('/api/schedule',sample))['jobs_completed']==1
check={'question':'Travel?','answer':'500 mm [S1]','passages':[{'id':'S1','text':'X travel 500 mm'}]}
assert json.loads(read('/api/audit',check))['verdict']=='CITATIONS_EXIST_NOT_PROVEN'
print('5/5 HTTP smoke checks passed')
