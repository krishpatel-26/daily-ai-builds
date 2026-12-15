"""Day 067: local Python HTTP dashboard for GripCheck and RevisionRadar."""
import json,os
from dataclasses import asdict
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from gripcheck.engine import Payload,evaluate,sweep
from revisionradar.engine import compare,numeric_delta,check_sources
ROOT=Path(__file__).resolve().parent
def sample(name): return json.loads((ROOT/'samples'/name).read_text(encoding='utf-8'))
def demo():
    p=sample('load.json'); rev=sample('revisions.json')
    return {'load_inputs':p,'gripcheck':evaluate(Payload(**p)),
            'sweep':sweep(Payload(**p),[1,2,3,4]),'revisions':rev,
            'diff':compare(rev['old'],rev['new'])}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(ROOT/'web'),**kwargs)
    def output(self,result,status=200):
        raw=json.dumps(result,ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/api/health':return self.output({'status':'ok','day':67,'engineering_screen_only':True})
        if path=='/api/demo':return self.output(demo())
        return super().do_GET()
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n<1 or n>500000:raise ValueError('Invalid payload length')
            d=json.loads(self.rfile.read(n));path=urlparse(self.path).path
            if path=='/api/grip':response=evaluate(Payload(**d))
            elif path=='/api/sweep':response=sweep(Payload(**d['payload']),d['part_masses'])
            elif path=='/api/diff':response=compare(d['old'],d['new'])
            elif path=='/api/delta':response=numeric_delta(d['old_value'],d['new_value'])
            elif path=='/api/citations':response=check_sources(d['rows'])
            else:return self.output({'error':'Not found'},404)
            return self.output(response)
        except (KeyError,ValueError,TypeError,AttributeError,OverflowError) as e:
            return self.output({'error':str(e)},400)
if __name__=='__main__':
    port=int(os.getenv('PORT','4267'))
    print(f'Day 067 dashboard: http://127.0.0.1:{port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
