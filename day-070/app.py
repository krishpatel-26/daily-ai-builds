"""Day 070 dual-engine local HTTP dashboard."""
import json,os
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from visiongauge.engine import fit,dimension,project
from faulttrace.engine import analyze,quality
ROOT=Path(__file__).resolve().parent
def sample(name):return json.loads((ROOT/'samples'/name).read_text())
def demo():
    c=fit(sample('calibration.json'))
    e=analyze(sample('events.json'))
    return {'calibration_points':sample('calibration.json'),'calibration':c,
       'measurement':dimension(c['parameters'],[100,100],[300,100],20,0.25),
       'alarm_events':sample('events.json'),'alarms':e,'quality':quality(e)}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT/'web'),**kw)
    def send_json(self,value,code=200):
        raw=json.dumps(value,ensure_ascii=False).encode()
        self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store')
        self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        p=urlparse(self.path).path
        if p=='/api/health':return self.send_json({'status':'ok','day':70,'hardware_connected':False})
        if p=='/api/demo':return self.send_json(demo())
        return super().do_GET()
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n<1 or n>500000:raise ValueError('Invalid payload length')
            data=json.loads(self.rfile.read(n));p=urlparse(self.path).path
            if p=='/api/calibrate':out=fit(data['points'])
            elif p=='/api/measure':out=dimension(data['parameters'],data['point_a'],data['point_b'],data['target_mm'],data['tolerance_mm'])
            elif p=='/api/alarms':out=analyze(data['events'],data.get('window_s',30))
            else:return self.send_json({'error':'Unknown route'},404)
            return self.send_json(out)
        except (TypeError,KeyError,ValueError,IndexError,OverflowError,AttributeError) as exc:
            return self.send_json({'error':str(exc)},400)
if __name__=='__main__':
    port=int(os.getenv('PORT','4270'))
    print(f'Day 070 dashboard http://127.0.0.1:{port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
