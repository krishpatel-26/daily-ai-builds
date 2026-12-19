"""Run python app.py first; then python scripts/smoke.py."""
import json
from urllib.request import Request,urlopen
BASE='http://127.0.0.1:4271'
def call(path,body=None):
    data=json.dumps(body).encode() if body is not None else None
    req=Request(BASE+path,data=data,headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=5) as r:
        if r.status!=200:raise AssertionError('Unexpected HTTP status')
        return r.read()
assert b'ShiftFlow' in call('/')
assert json.loads(call('/api/health'))['status']=='ok'
d=json.loads(call('/api/demo'))
assert d['shift_results'][0]['total_good_parts']==290
assert json.loads(call('/api/shift',d['shift_inputs']))['cycles']==296
assert json.loads(call('/api/sensors',d['sensor_inputs']))['review_required'] is True
print('5/5 HTTP smoke checks passed')
