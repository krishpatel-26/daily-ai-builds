"""Day 072 localhost JSON API and dashboard, Python standard library."""
import json, os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from amrmission.engine import Mission, evaluate as mission_evaluate, compare
from interlockproof.engine import inspect, audit_mapping
ROOT=Path(__file__).resolve().parent
def sample(name):return json.loads((ROOT/'samples'/name).read_text())
def demo():
    m=sample('mission.json');e=sample('trace.json');io=sample('signals.json')
    return {'mission_inputs':m,'mission':mission_evaluate(Mission(**m)),
        'speeds':compare(Mission(**m),[.5,1,1.5]),'trace_inputs':e,
        'trace_audit':inspect(e),'signals':io,'mapping_audit':audit_mapping(io)}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'web'),**kwargs)
    def send_json(self,v,status=200):
        b=json.dumps(v,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store')
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        p=urlparse(self.path).path
        if p=='/api/health':return self.send_json({'status':'ok','day':72,'hardware_connected':False})
        if p=='/api/demo':return self.send_json(demo())
        return super().do_GET()
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n<1 or n>500000:raise ValueError('Invalid payload length')
            d=json.loads(self.rfile.read(n));p=urlparse(self.path).path
            if p=='/api/mission':r=mission_evaluate(Mission(**d))
            elif p=='/api/mission-compare':r=compare(Mission(**d['mission']),d['speeds'])
            elif p=='/api/trace':r=inspect(d['events'],d.get('max_gap_s',10))
            elif p=='/api/mapping':r=audit_mapping(d['rows'])
            else:return self.send_json({'error':'Not found'},404)
            return self.send_json(r)
        except (KeyError,TypeError,ValueError,AttributeError,OverflowError) as exc:
            return self.send_json({'error':str(exc)},400)
if __name__=='__main__':
    port=int(os.getenv('PORT','4272'))
    print(f'Day 072 dashboard http://127.0.0.1:{port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
