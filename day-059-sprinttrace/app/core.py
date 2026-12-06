"""Persistent issue tracking, deterministic triage and requirements traceability."""
import os, re, sqlite3, json
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(os.environ.get('SPRINTTRACE_DB', str(Path(__file__).resolve().parent.parent / 'sprinttrace.sqlite3')))
STATES = ('Backlog', 'To Do', 'In Progress', 'In Review', 'Done')
PRIORITIES = ('Critical', 'High', 'Medium', 'Low')
TYPES = ('Story', 'Task', 'Bug', 'Requirement')

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS issues (
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
          description TEXT NOT NULL DEFAULT '', type TEXT NOT NULL DEFAULT 'Task',
          status TEXT NOT NULL DEFAULT 'Backlog', priority TEXT NOT NULL DEFAULT 'Medium',
          assignee TEXT NOT NULL DEFAULT 'Unassigned', points INTEGER NOT NULL DEFAULT 0,
          sprint TEXT NOT NULL DEFAULT 'Sprint 01', created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS dependencies (
          issue_id INTEGER NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
          depends_on INTEGER NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
          PRIMARY KEY(issue_id, depends_on), CHECK(issue_id != depends_on)
        );
        CREATE TABLE IF NOT EXISTS evidence (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          issue_id INTEGER NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
          kind TEXT NOT NULL, reference TEXT NOT NULL,
          outcome TEXT NOT NULL DEFAULT 'Pending', notes TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS activity (
          id INTEGER PRIMARY KEY AUTOINCREMENT, issue_id INTEGER NOT NULL,
          action TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT NOT NULL
        );
        """)

def one(db, iid):
    row = db.execute('SELECT * FROM issues WHERE id=?', (iid,)).fetchone()
    if row is None: raise ValueError('Issue not found')
    item = dict(row)
    item['key'] = f'SPT-{iid:03d}'
    item['dependencies'] = [r['depends_on'] for r in db.execute('SELECT depends_on FROM dependencies WHERE issue_id=? ORDER BY depends_on', (iid,))]
    item['evidence'] = [dict(r) for r in db.execute('SELECT * FROM evidence WHERE issue_id=? ORDER BY id', (iid,))]
    item['blocked'] = any(db.execute('SELECT status FROM issues WHERE id=?', (i,)).fetchone()['status'] != 'Done' for i in item['dependencies'])
    return item

def list_issues():
    with connect() as db:
        ids = [r['id'] for r in db.execute('SELECT id FROM issues ORDER BY id')]
        return [one(db, i) for i in ids]

def log(db, iid, action, detail):
    db.execute('INSERT INTO activity(issue_id,action,detail,created_at) VALUES(?,?,?,?)',(iid,action,detail,now()))

def add_issue(data):
    title = str(data.get('title','')).strip()
    if not title or len(title)>200: raise ValueError('Title must contain 1–200 characters')
    status = data.get('status','Backlog'); priority=data.get('priority','Medium'); typ=data.get('type','Task')
    if status not in STATES or priority not in PRIORITIES or typ not in TYPES: raise ValueError('Invalid status, priority or type')
    pts = data.get('points',0)
    if type(pts) is not int or not 0<=pts<=100: raise ValueError('Points must be 0–100')
    with connect() as db:
        stamp = now()
        cur=db.execute("""INSERT INTO issues(title,description,type,status,priority,assignee,points,sprint,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?)""",(title,str(data.get('description',''))[:4000],typ,status,priority,str(data.get('assignee','Unassigned'))[:100],pts,str(data.get('sprint','Sprint 01'))[:80],stamp,stamp))
        iid=cur.lastrowid
        log(db,iid,'created',title)
        return one(db,iid)

def update_issue(iid, changes):
    permitted={'title','description','type','status','priority','assignee','points','sprint'}
    changes={k:v for k,v in changes.items() if k in permitted}
    if not changes: raise ValueError('No editable fields supplied')
    if 'title' in changes and (not str(changes['title']).strip() or len(str(changes['title']))>200): raise ValueError('Invalid title')
    for field, allowed in (('status',STATES),('priority',PRIORITIES),('type',TYPES)):
        if field in changes and changes[field] not in allowed: raise ValueError(f'Invalid {field}')
    if 'points' in changes and (type(changes['points']) is not int or not 0<=changes['points']<=100): raise ValueError('Points must be 0–100')
    with connect() as db:
        old=one(db,iid)
        if changes.get('status')=='Done' and old['blocked']:
            raise ValueError('Cannot complete an issue while its dependencies are unfinished')
        for k in ('title','description','assignee','sprint'):
            if k in changes: changes[k]=str(changes[k]).strip()[:4000 if k=='description' else 200]
        cols=','.join(k+'=?' for k in changes)
        db.execute(f'UPDATE issues SET {cols},updated_at=? WHERE id=?',(*changes.values(),now(),iid))
        log(db,iid,'updated',json.dumps(changes,ensure_ascii=False))
        return one(db,iid)

def add_dependency(iid, depends_on):
    with connect() as db:
        one(db,iid);one(db,depends_on)
        if iid==depends_on: raise ValueError('An issue cannot depend on itself')
        def walk(current, seen):
            if current==iid: return True
            if current in seen: return False
            seen.add(current)
            return any(walk(r['depends_on'],seen) for r in db.execute('SELECT depends_on FROM dependencies WHERE issue_id=?',(current,)))
        if walk(depends_on,set()): raise ValueError('Circular dependency rejected')
        db.execute('INSERT OR IGNORE INTO dependencies(issue_id,depends_on) VALUES(?,?)',(iid,depends_on))
        log(db,iid,'dependency',f'depends on SPT-{depends_on:03d}')
        return one(db,iid)

def add_evidence(iid,data):
    kind=str(data.get('kind','Test'))
    if kind not in ('Test','Requirement','Source','PR'): raise ValueError('Invalid evidence type')
    reference=str(data.get('reference','')).strip()
    if not reference or len(reference)>300: raise ValueError('Reference must contain 1–300 characters')
    outcome=str(data.get('outcome','Pending'))
    if outcome not in ('Pending','Pass','Fail'): raise ValueError('Invalid outcome')
    with connect() as db:
        one(db,iid)
        db.execute('INSERT INTO evidence(issue_id,kind,reference,outcome,notes) VALUES(?,?,?,?,?)',(iid,kind,reference,outcome,str(data.get('notes',''))[:500]))
        log(db,iid,'evidence',f'{kind}: {reference} ({outcome})')
        return one(db,iid)

def activities(iid=None):
    with connect() as db:
        if iid is not None: one(db,iid)
        rows=db.execute('SELECT * FROM activity '+ ('WHERE issue_id=? ' if iid is not None else '') +'ORDER BY id DESC LIMIT 100', ((iid,) if iid is not None else ())).fetchall()
        return [dict(r) for r in rows]

def triage(description):
    """Explainable deterministic heuristics; no model or external API."""
    text=description.lower()
    rules=[('Critical',r'\b(security breach|data loss|production down|ransomware|credential leak)\b','Production/security risk'),
           ('High',r'\b(crash|broken|incorrect results?|missing records?|corrupt|failed|timeout|duplicate)\b','Functional or data-integrity risk'),
           ('Medium',r'\b(improve|slow|latency|optimi[sz]e|incomplete)\b','Performance or quality improvement')]
    for priority,pat,reason in rules:
        if re.search(pat,text): return {'priority':priority,'reason':reason,'method':'deterministic keyword rules','matched_terms':re.findall(pat,text)}
    return {'priority':'Low','reason':'No elevated-risk keywords detected','method':'deterministic keyword rules','matched_terms':[]}

def metrics(issues):
    total=len(issues); done=sum(i['status']=='Done' for i in issues)
    blocked=sum(i['blocked'] and i['status']!='Done' for i in issues)
    points=sum(i['points'] for i in issues if i['status']=='Done')
    requirements=[i for i in issues if i['type']=='Requirement']
    verified=sum(any(e['kind']=='Test' and e['outcome']=='Pass' for e in i['evidence']) for i in requirements)
    return {'total':total,'done':done,'blocked':blocked,'completed_points':points,'requirements':len(requirements),'requirements_with_passing_tests':verified,'coverage_percent':round(100*verified/len(requirements),1) if requirements else 0}

def seed():
    if list_issues(): return 0
    examples=[
      ('Preserve PDF page bounding boxes','Requirement','Done','High','Krish',5),
      ('Recover complete FANUC XYZ specification row','Bug','In Progress','High','Krish',8),
      ('Build table-aware retrieval','Story','To Do','High','Backend',8),
      ('Add source-grounded abstention logic','Requirement','In Review','Critical','AI Engineer',5),
      ('Add citation verification tests','Task','Done','High','QA',3),
      ('Cross-page table continuity','Story','Backlog','Medium','Backend',13),
      ('Scan incoming email attachments for malware','Requirement','Backlog','Critical','Security',8),
      ('Investigate vertical table extraction','Bug','To Do','High','Research',5),
      ('Publish evidence evaluation report','Task','Backlog','Medium','QA',3),
      ('Fix missing table-cell attribution','Bug','Backlog','High','Backend',8),
    ]
    ids=[]
    for title,typ,status,priority,assignee,points in examples:
        ids.append(add_issue(dict(title=title,type=typ,status=status,priority=priority,assignee=assignee,points=points,description='Synthetic EvidenceDock engineering backlog item.'))['id'])
    add_dependency(ids[2],ids[1]);add_dependency(ids[8],ids[4]);add_dependency(ids[9],ids[7])
    add_evidence(ids[0],{'kind':'Test','reference':'test_pdf_coordinates.py::test_bbox','outcome':'Pass'})
    add_evidence(ids[3],{'kind':'Test','reference':'test_unsupported_answers.py::test_abstention','outcome':'Pending'})
    add_evidence(ids[4],{'kind':'PR','reference':'PR-014 citation-id validation','outcome':'Pass'})
    return len(ids)
