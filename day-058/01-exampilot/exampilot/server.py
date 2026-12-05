import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from .core import report,plan,sample,downloads
WEB=Path(__file__).resolve().parents[1]/'web'
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  u=urlparse(self.path)
  q=parse_qs(u.query)
  try:
   seed=int(q.get('seed',['58'])[0]);count=int(q.get('count',['420'])[0]);minimum=float(q.get('minimum',['0.75'])[0])
   if not 0<=seed<=100000 or not 0<=minimum<=1:raise ValueError('seed or threshold outside supported range')
   if u.path=='/api/report':return self.reply(200,json.dumps(report(seed,count,minimum)).encode(),'application/json')
   if u.path.startswith('/download/'):
    kind=u.path.split('/')[-1]
    data=downloads(plan(sample(seed,count),minimum=minimum),kind)
    return self.reply(200,data,'text/csv; charset=utf-8',filename=kind+'.csv')
  except ValueError as e:return self.reply(400,json.dumps({'error':str(e)}).encode(),'application/json')
  paths={'/':'index.html','/index.html':'index.html','/app.js':'app.js','/style.css':'style.css'}
  if u.path not in paths:return self.reply(404,b'Not found','text/plain')
  f=WEB/paths[u.path]
  return self.reply(200,f.read_bytes(),{'.html':'text/html','.css':'text/css','.js':'text/javascript'}[f.suffix])
 def reply(self,status,body,kind,filename=None):
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
  if filename:self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
  self.end_headers();self.wfile.write(body)
 def log_message(self,*args):pass
if __name__=='__main__':
 print('ExamPilot http://127.0.0.1:4220');ThreadingHTTPServer(('127.0.0.1',4220),Handler).serve_forever()
