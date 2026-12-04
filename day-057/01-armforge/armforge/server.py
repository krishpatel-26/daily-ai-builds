from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json
from urllib.parse import urlparse,parse_qs
from .experiment import run,benchmark
ROOT=Path(__file__).resolve().parents[1]/'web'
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  u=urlparse(self.path)
  if u.path=='/api/report':
   try:
    seed=int(parse_qs(u.query).get('seed',['57'])[0])
    if not 0<=seed<=100000:raise ValueError()
    return self.reply(200,json.dumps({'run':run(seed),'benchmark':benchmark()}).encode(),'application/json')
   except ValueError:return self.reply(400,b'{"error":"invalid seed"}','application/json')
  files={'/':'index.html','/index.html':'index.html','/style.css':'style.css','/app.js':'app.js'}
  if u.path not in files:return self.reply(404,b'not found','text/plain')
  f=ROOT/files[u.path];return self.reply(200,f.read_bytes(),{'.html':'text/html','.css':'text/css','.js':'text/javascript'}[f.suffix])
 def reply(self,status,data,mime):
  self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
 def log_message(self,*args):pass
if __name__=='__main__':
 print('ArmForge http://127.0.0.1:4218');ThreadingHTTPServer(('127.0.0.1',4218),Handler).serve_forever()
