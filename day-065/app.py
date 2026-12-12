"""Day 065 local-only HTTP workbench, Python standard library."""
import json
import os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from cycletwin.engine import Station, evaluate, compare, handshake
from proofledger.engine import audit, claim_verdict

ROOT=Path(__file__).resolve().parent
def sample(name):
    return json.loads((ROOT/'samples'/name).read_text(encoding='utf-8'))

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT/'web'), **kwargs)
    def api(self):
        path=urlparse(self.path).path
        if path=='/api/health': return {'status':'ok','version':'0.1','simulation_only':True}
        if path=='/api/demo':
            stations=[evaluate(Station(**r)) for r in sample('stations.json')]
            baseline=Station(**sample('stations.json')[0])
            return {'stations':stations,'what_if':compare(baseline,20),
                    'handshake':handshake(dict(cycle_done=True,spindle_stopped=True,tool_clear=True,exchange_position=True,door_open=False,outfeed_available=True,robot_link_fresh=True)),
                    'evidence':audit(**sample('evidence.json'))}
        raise KeyError('Not found')
    def payload(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n>500_000 or n<0: raise ValueError('Request too large')
            return json.loads(self.rfile.read(n))
        except (ValueError, json.JSONDecodeError) as e: raise ValueError('Invalid JSON payload') from e
    def respond(self, body, code=200):
        raw=json.dumps(body,ensure_ascii=False).encode('utf-8')
        self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        if urlparse(self.path).path.startswith('/api/'):
            try: self.respond(self.api())
            except KeyError: self.respond({'error':'Not found'},404)
        else: super().do_GET()
    def do_POST(self):
        try:
            data=self.payload()
            path=urlparse(self.path).path
            if path=='/api/cycle': result=evaluate(Station(**data))
            elif path=='/api/compare':
                station=Station(**data['station']); result=compare(station,float(data['target_exchange_s']))
            elif path=='/api/handshake': result=handshake(data)
            elif path=='/api/audit': result=audit(data['expected'],data['extracted'])
            elif path=='/api/claim': result=claim_verdict(data['claim'],data['sources'])
            else: return self.respond({'error':'Not found'},404)
            self.respond(result)
        except (TypeError,ValueError,KeyError,AttributeError) as e:
            self.respond({'error':str(e)},400)

if __name__=='__main__':
    host='127.0.0.1'; port=int(os.getenv('PORT','4265'))
    print(f'Day 065 dashboard: http://{host}:{port}',flush=True)
    ThreadingHTTPServer((host,port),Handler).serve_forever()
