"""FastAPI routes and local dashboard for SprintTrace."""
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from . import core

@asynccontextmanager
async def lifespan(app):
    core.init_db()
    yield

app=FastAPI(title='SprintTrace',description='Jira-style engineering tracker with traceability',version='0.1',lifespan=lifespan)

class IssueCreate(BaseModel):
    title:str; description:str=''; type:str='Task'; status:str='Backlog'; priority:str='Medium'; assignee:str='Unassigned'; points:int=0; sprint:str='Sprint 01'
class IssuePatch(BaseModel):
    title:str|None=None; description:str|None=None; type:str|None=None; status:str|None=None; priority:str|None=None; assignee:str|None=None; points:int|None=None; sprint:str|None=None
class Dependency(BaseModel):
    depends_on:int
class Evidence(BaseModel):
    kind:str='Test'; reference:str; outcome:str='Pending'; notes:str=''
class Triage(BaseModel):
    description:str

def invoke(func,*args):
    try: return func(*args)
    except ValueError as e: raise HTTPException(400,str(e))

@app.get('/')
def home(): return FileResponse(Path(__file__).parent/'static'/'index.html')
@app.get('/app.js')
def script(): return FileResponse(Path(__file__).parent/'static'/'app.js',media_type='text/javascript')
@app.get('/style.css')
def styles(): return FileResponse(Path(__file__).parent/'static'/'style.css',media_type='text/css')
@app.get('/api/health')
def health(): return {'status':'ok','storage':'SQLite','triage':'deterministic rules'}
@app.get('/api/issues')
def issues(): return core.list_issues()
@app.get('/api/issues/{iid}')
def issue(iid:int):
    with core.connect() as db: return invoke(core.one,db,iid)
@app.post('/api/issues',status_code=201)
def create(data:IssueCreate): return invoke(core.add_issue,data.model_dump())
@app.patch('/api/issues/{iid}')
def patch(iid:int,data:IssuePatch): return invoke(core.update_issue,iid,data.model_dump(exclude_unset=True))
@app.post('/api/issues/{iid}/dependencies')
def dependency(iid:int,data:Dependency): return invoke(core.add_dependency,iid,data.depends_on)
@app.post('/api/issues/{iid}/evidence')
def evidence(iid:int,data:Evidence): return invoke(core.add_evidence,iid,data.model_dump())
@app.get('/api/activities')
def activity(): return core.activities()
@app.get('/api/metrics')
def metrics(): return core.metrics(core.list_issues())
@app.post('/api/triage')
def triage(data:Triage): return core.triage(data.description)
@app.post('/api/demo/seed')
def seed(): return {'created':core.seed()}
@app.get('/api/export.csv')
def export():
    import csv,io
    items=core.list_issues(); b=io.StringIO(); w=csv.writer(b)
    w.writerow(['Key','Title','Type','Status','Priority','Assignee','Points','Sprint','Blocked','Evidence Count'])
    for x in items:w.writerow([x['key'],x['title'],x['type'],x['status'],x['priority'],x['assignee'],x['points'],x['sprint'],x['blocked'],len(x['evidence'])])
    return Response(b.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="sprinttrace-issues.csv"'})
