"""Day 071 localhost dashboard and JSON API (Python standard library)."""
import json,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from shiftflow.engine import Shift,evaluate as shift_evaluate,plan,compare,savings_per_day
from sensorvote.engine import Reading,evaluate as sensor_evaluate,batch
ROOT=Path(__file__).resolve().parent
def sample(name):return json.loads((ROOT/'samples'/name).read_text(encoding='utf-8'))
def demo():
    shift=sample('shift.json'); sensors=sample('readings.json')
    return {'shift_inputs':shift,'shift_results':compare(Shift(**shift)),
        'sensor_inputs':sensors,'sensor_result':sensor_evaluate(
           [Reading(**r) for r in sensors['readings']],sensors['now_s'],
           sensors['max_age_s'],sensors['policy'])}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'web'),**kwargs)
    def reply(self,data,status=200):
        raw=json.dumps(data,ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store')
        self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/api/health':return self.reply({'status':'ok','day':71,'simulation_only':True})
        if path=='/api/demo':return self.reply(demo())
        return super().do_GET()
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n<1 or n>500000:raise ValueError('Invalid request size')
            d=json.loads(self.rfile.read(n));p=urlparse(self.path).path
            if p=='/api/shift':r=shift_evaluate(Shift(**d))
            elif p=='/api/shift-plan':r=plan([Shift(**x) for x in d['shifts']])
            elif p=='/api/shift-compare':r=compare(Shift(**d['shift']),d.get('shift_counts',[1,2,3]))
            elif p=='/api/savings':r=savings_per_day(d['parts'],d['seconds_saved'])
            elif p=='/api/sensors':
                r=sensor_evaluate([Reading(**x) for x in d['readings']],d['now_s'],
                     d.get('max_age_s',2.0),d.get('policy','unanimous'))
            elif p=='/api/sensor-batch':r=batch(d['samples'])
            else:return self.reply({'error':'Unknown route'},404)
            return self.reply(r)
        except (TypeError,ValueError,KeyError,AttributeError,OverflowError,IndexError) as e:
            return self.reply({'error':str(e)},400)
if __name__=='__main__':
    port=int(os.getenv('PORT','4271'))
    print(f'Day 071 dashboard: http://127.0.0.1:{port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
