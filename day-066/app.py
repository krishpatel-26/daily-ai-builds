"""Day 066 localhost HTTP dashboard and JSON API. No third-party packages."""
import json,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from queuepilot.engine import Job,dispatch,compare
from citationguard.engine import audit,rank_candidates
ROOT=Path(__file__).resolve().parent

def demo():
    j=json.loads((ROOT/'samples/jobs.json').read_text())
    e=json.loads((ROOT/'samples/passages.json').read_text())
    jobs=[Job(**{**r,'requires':tuple(r.get('requires',[]))}) for r in j]
    return {'queue':compare(jobs,2),'citation':audit(e['question'],e['answer'],e['passages']),'jobs':j,'evidence':e}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'web'),**kwargs)
    def sendjson(self,data,status=200):
        raw=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/api/health':return self.sendjson({'status':'ok','day':66,'simulation_only':True})
        if path=='/api/demo':return self.sendjson(demo())
        return super().do_GET()
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0))
            if n<=0 or n>500000:raise ValueError('Invalid payload size')
            data=json.loads(self.rfile.read(n)); path=urlparse(self.path).path
            if path=='/api/schedule':
                jobs=[Job(**{**r,'requires':tuple(r.get('requires',[]))}) for r in data['jobs']]
                result=dispatch(jobs,int(data.get('robots',2)),data.get('policy','priority'))
            elif path=='/api/compare':
                jobs=[Job(**{**r,'requires':tuple(r.get('requires',[]))}) for r in data['jobs']]
                result=compare(jobs,int(data.get('robots',2)))
            elif path=='/api/audit':result=audit(data['question'],data['answer'],data['passages'])
            elif path=='/api/retrieve':result=rank_candidates(data['query'],data['passages'],int(data.get('top_k',5)))
            else:return self.sendjson({'error':'Not found'},404)
            return self.sendjson(result)
        except (ValueError,TypeError,KeyError,AttributeError,json.JSONDecodeError) as exc:return self.sendjson({'error':str(exc)},400)

if __name__=='__main__':
    port=int(os.environ.get('PORT','4266'))
    print(f'Day 066 http://127.0.0.1:{port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
