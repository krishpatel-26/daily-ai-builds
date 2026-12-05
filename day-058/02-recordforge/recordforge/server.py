import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from .core import report,sample,reconcile,preview_export,exception_export,raw_export,parse_csv
WEB=Path(__file__).resolve().parents[1]/'web'
class Handler(BaseHTTPRequestHandler):
 def do_POST(self):
  if self.path!='/api/reconcile':return self.reply(404,b'Not found','text/plain')
  try:
   length=int(self.headers.get('Content-Length','0'))
   if not 0<length<=2_000_000:raise ValueError('Request must be within 2 MB')
   payload=json.loads(self.rfile.read(length).decode('utf-8'))
   if not isinstance(payload,dict):raise ValueError('Expected an object')
   master=parse_csv(payload.get('master_csv',''),('student_id','name','programme'))
   marks=parse_csv(payload.get('marks_csv',''),('student_id','subject','marks'))
   if not 1<=len(master)<=5000 or len(marks)>30000:raise ValueError('Too many rows')
   result=reconcile(master,marks)
   data={'metrics':result['metrics'],'issues':result['issues'][:60],'issue_types':dict(__import__('collections').Counter(x['type'] for x in result['issues'])),'students':result['students'][:40],'approval_status':'BLOCKED' if result['issues'] or result['missing'] else 'REQUIRES HUMAN APPROVAL', 'missing_count':len(result['missing'])}
   return self.reply(200,json.dumps(data).encode(),'application/json')
  except (ValueError,UnicodeDecodeError,TypeError,KeyError,AttributeError,json.JSONDecodeError) as err:
   return self.reply(400,json.dumps({'error':str(err)}).encode(),'application/json')
 def do_GET(self):
  u=urlparse(self.path);q=parse_qs(u.query)
  try:
   seed=int(q.get('seed',['58'])[0]);count=int(q.get('count',['650'])[0]);pass_mark=int(q.get('pass_mark',['40'])[0])
   if not 0<=seed<=100000:raise ValueError('invalid seed')
   if u.path=='/api/report':return self.reply(200,json.dumps(report(seed,count,pass_mark)).encode(),'application/json')
   if u.path.startswith('/download/'):
    kind=u.path.split('/')[-1];result=reconcile(*sample(seed,count),pass_mark)
    functions={'preview':preview_export,'exceptions':exception_export,'input_marks':raw_export}
    if kind not in functions:raise ValueError('Unsupported export')
    return self.reply(200,functions[kind](result),'text/csv; charset=utf-8',kind+'.csv')
  except ValueError as e:return self.reply(400,json.dumps({'error':str(e)}).encode(),'application/json')
  files={'/':'index.html','/index.html':'index.html','/app.js':'app.js','/style.css':'style.css'}
  if u.path not in files:return self.reply(404,b'Not Found','text/plain')
  f=WEB/files[u.path];return self.reply(200,f.read_bytes(),{'.html':'text/html','.js':'text/javascript','.css':'text/css'}[f.suffix])
 def reply(self,status,content,mime,download=None):
  self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(content)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
  if download:self.send_header('Content-Disposition',f'attachment; filename="{download}"')
  self.end_headers();self.wfile.write(content)
 def log_message(self,*args):pass
if __name__=='__main__':
 print('RecordForge http://127.0.0.1:4221');ThreadingHTTPServer(('127.0.0.1',4221),Handler).serve_forever()
