"""Day 068 localhost engineering workbench; Python standard library only."""
import json,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from buffersim.engine import Line,simulate,compare
from unitguard.engine import convert,reconcile,UNITS
ROOT=Path(__file__).resolve().parent
def sample(name):return json.loads((ROOT/'samples'/name).read_text(encoding='utf-8'))
def demo():
 line=sample('line.json');units=sample('units.json')
 return {'line':line,'simulation':simulate(Line(**line)),
         'capacities':compare(Line(**line),[0,1,3,5,10]),
         'unit_data':units,'reconciliation':reconcile(**units),
         'supported_units':sorted(UNITS)}
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'web'),**kwargs)
 def send_json(self,data,code=200):
  raw=json.dumps(data,ensure_ascii=False).encode('utf-8')
  self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8')
  self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store')
  self.end_headers();self.wfile.write(raw)
 def do_GET(self):
  p=urlparse(self.path).path
  if p=='/api/health':return self.send_json({'status':'ok','day':68,'simulation_only':True})
  if p=='/api/demo':return self.send_json(demo())
  return super().do_GET()
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length','0'))
   if n<1 or n>500000:raise ValueError('Invalid payload size')
   d=json.loads(self.rfile.read(n));p=urlparse(self.path).path
   if p=='/api/simulate':result=simulate(Line(**d))
   elif p=='/api/compare':result=compare(Line(**d['line']),d['capacities'])
   elif p=='/api/convert':result=convert(d['value'],d['from_unit'],d['to_unit'])
   elif p=='/api/reconcile':result=reconcile(d['expected'],d['actual'],d.get('relative_tolerance','0.001'))
   else:return self.send_json({'error':'Not found'},404)
   return self.send_json(result)
  except (ValueError,KeyError,TypeError,OverflowError,AttributeError) as e:
   return self.send_json({'error':str(e)},400)
if __name__=='__main__':
 port=int(os.environ.get('PORT','4268'))
 print(f'Day 068 dashboard: http://127.0.0.1:{port}',flush=True)
 ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
