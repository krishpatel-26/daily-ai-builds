"""Run app.py first. This checks the localhost API and static dashboard."""
import json
from urllib.request import Request,urlopen
BASE='http://127.0.0.1:4269'
def request(path,body=None):
 req=Request(BASE+path,data=json.dumps(body).encode('utf-8') if body is not None else None,
             headers={'Content-Type':'application/json'})
 with urlopen(req,timeout=5) as r:
  assert r.status==200
  return r.read()
assert b'VariantSafe' in request('/')
assert json.loads(request('/api/health'))['status']=='ok'
demo=json.loads(request('/api/demo'))
assert demo['variant_check']['total']==4
assert json.loads(request('/api/variant',{'observation':demo['observations'][0],'policy':'cross_check'}))['decision']=='CONSISTENT'
assert json.loads(request('/api/io-map',{'signals':demo['signals']}))['signal_count']==7
print('5/5 local HTTP checks passed')
