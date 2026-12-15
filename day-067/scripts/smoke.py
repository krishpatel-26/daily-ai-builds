"""Basic local HTTP smoke checks. Start app.py before running this."""
import json
from urllib.request import urlopen, Request
base='http://127.0.0.1:4267'
def check(path,data=None):
    req=Request(base+path,data=json.dumps(data).encode() if data is not None else None,
                headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=5) as r:
        if r.status!=200: raise AssertionError(r.status)
        return r.read()
assert b'GripCheck' in check('/')
assert json.loads(check('/api/health'))['status']=='ok'
d=json.loads(check('/api/demo'))
assert d['gripcheck']['combined_mass_kg']==4.1
g=json.loads(check('/api/grip',d['load_inputs']))
assert g['payload_screen_pass'] is True
r=json.loads(check('/api/diff',d['revisions']))
assert r['counts']['CHANGED']==2
print('5/5 HTTP smoke checks passed')
