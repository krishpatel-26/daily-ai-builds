"""Start app.py before executing this localhost smoke script."""
import json
from urllib.request import Request,urlopen
BASE='http://127.0.0.1:4270'
def get(path,body=None):
    data=json.dumps(body).encode() if body is not None else None
    req=Request(BASE+path,data=data,headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=5) as r:
        assert r.status==200
        return r.read()
assert b'VisionGauge' in get('/')
assert json.loads(get('/api/health'))['status']=='ok'
d=json.loads(get('/api/demo'))
assert d['calibration']['points']==5
assert json.loads(get('/api/measure',{'parameters':d['calibration']['parameters'],'point_a':[100,100],'point_b':[300,100],'target_mm':20,'tolerance_mm':.25}))['within_tolerance']
assert json.loads(get('/api/alarms',{'events':d['alarm_events'],'window_s':30}))['processed_events']==6
print('5/5 local HTTP checks passed')
