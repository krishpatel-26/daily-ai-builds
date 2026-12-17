"""Day 069 local-only Python web app: VariantSafe + SignalMap."""
import json,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from variantsafe.engine import Observation,assess,evaluate_batch
from signalmap.engine import Signal,validate_map,audit_trace
ROOT=Path(__file__).resolve().parent
def sample(name): return json.loads((ROOT/'samples'/name).read_text(encoding='utf-8'))
def demo():
 v=sample('variants.json');s=sample('signals.json');t=sample('trace.json')
 return {'observations':v,'signals':s,'trace':t,
         'variant_check':evaluate_batch([Observation(**x) for x in v]),
         'io_review':validate_map([Signal(**x) for x in s]),
         'trace_review':audit_trace(t)}
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(ROOT/'web'),**kw)
 def output(self,data,status=200):
  raw=json.dumps(data,ensure_ascii=False).encode('utf-8')
  self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8')
  self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store')
  self.end_headers();self.wfile.write(raw)
 def do_GET(self):
  p=urlparse(self.path).path
  if p=='/api/health':return self.output({'status':'ok','day':69,'simulation_only':True})
  if p=='/api/demo':return self.output(demo())
  return super().do_GET()
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length','0'))
   if n<1 or n>500000:raise ValueError('Invalid request size')
   d=json.loads(self.rfile.read(n));p=urlparse(self.path).path
   if p=='/api/variant':r=assess(Observation(**d['observation']),d.get('policy','cross_check'))
   elif p=='/api/variant-batch':r=evaluate_batch([Observation(**x) for x in d['observations']],d.get('policy','cross_check'))
   elif p=='/api/io-map':r=validate_map([Signal(**x) for x in d['signals']])
   elif p=='/api/trace':r=audit_trace(d['events'])
   else:return self.output({'error':'Not found'},404)
   return self.output(r)
  except (KeyError,ValueError,TypeError,AttributeError) as e:return self.output({'error':str(e)},400)
if __name__=='__main__':
 port=int(os.getenv('PORT','4269'));print(f'Day 069 dashboard http://127.0.0.1:{port}',flush=True)
 ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
