import json
from urllib.request import urlopen,Request
BASE='http://127.0.0.1:4272'
def call(path,body=None):
    req=Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=5) as r:
        assert r.status==200
        return r.read()
assert b'AMR MissionLab' in call('/')
assert json.loads(call('/api/health'))['status']=='ok'
d=json.loads(call('/api/demo'))
assert d['mission']['distance_m']==27
assert json.loads(call('/api/mission',d['mission_inputs']))['distance_m']==27
assert json.loads(call('/api/trace',{'events':d['trace_inputs']}))['issues'][0]['code']=='UNCLAMP_PRECONDITION_FAILED'
print('5/5 HTTP smoke checks passed')
