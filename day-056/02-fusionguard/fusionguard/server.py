"""Loopback-only local demo server."""
import json
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from .core import report
ROOT=Path(__file__).resolve().parent.parent/'web'
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  u=urlparse(self.path)
  if u.path=='/api/report':
   try:
    seed=int(parse_qs(u.query).get('seed',['56'])[0]);assert 0<=seed<=10000
    return self.send_body(200,json.dumps(report(seed)).encode(),'application/json')
   except (ValueError,AssertionError):return self.send_body(400,b'{"error":"seed must be 0..10000"}','application/json')
  files={'/':'index.html','/index.html':'index.html','/style.css':'style.css','/app.js':'app.js'}
  if u.path not in files:return self.send_body(404,b'Not found','text/plain')
  f=ROOT/files[u.path];return self.send_body(200,f.read_bytes(),{'.html':'text/html','.css':'text/css','.js':'text/javascript'}[f.suffix])
 def send_body(self,status,body,mime):
  self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(body)
 def log_message(self,*args):pass
if __name__=='__main__':
 print('FusionGuard http://127.0.0.1:4217');ThreadingHTTPServer(('127.0.0.1',4217),Handler).serve_forever()