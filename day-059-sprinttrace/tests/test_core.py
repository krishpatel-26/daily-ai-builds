import pytest
from fastapi.testclient import TestClient
from app import core
from app.api import app

@pytest.fixture(autouse=True)
def isolated_db(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'DB_PATH',tmp_path/'test.sqlite3')
    core.init_db()

def issue(title='Test issue',**kwargs): return core.add_issue(dict(title=title,**kwargs))

def test_create_and_list():
    i=issue(); assert i['key']=='SPT-001';assert len(core.list_issues())==1

def test_reject_blank_title():
    with pytest.raises(ValueError): issue(' ')

def test_invalid_status():
    with pytest.raises(ValueError): issue(status='Deleted')

def test_invalid_priority():
    with pytest.raises(ValueError): issue(priority='Super high')

def test_update_issue():
    i=issue();j=core.update_issue(i['id'],{'status':'In Review','points':5});assert (j['status'],j['points'])==('In Review',5)

def test_unknown_issue():
    with pytest.raises(ValueError): core.update_issue(50,{'status':'Done'})

def test_dependency_blocks_done():
    a=issue('Prerequisite');b=issue('Dependent');core.add_dependency(b['id'],a['id']);assert core.list_issues()[1]['blocked']
    with pytest.raises(ValueError): core.update_issue(b['id'],{'status':'Done'})
    core.update_issue(a['id'],{'status':'Done'});core.update_issue(b['id'],{'status':'Done'});assert not core.list_issues()[1]['blocked']

def test_self_dependency():
    a=issue()
    with pytest.raises(ValueError): core.add_dependency(a['id'],a['id'])

def test_dependency_cycle():
    a=issue('A');b=issue('B');c=issue('C');core.add_dependency(b['id'],a['id']);core.add_dependency(c['id'],b['id'])
    with pytest.raises(ValueError):core.add_dependency(a['id'],c['id'])

def test_evidence_and_coverage():
    a=issue(type='Requirement');assert core.metrics(core.list_issues())['coverage_percent']==0
    core.add_evidence(a['id'],{'kind':'Test','reference':'tests/test_example.py','outcome':'Pass'})
    assert core.metrics(core.list_issues())['coverage_percent']==100

def test_failed_evidence_not_counted():
    a=issue(type='Requirement');core.add_evidence(a['id'],{'kind':'Test','reference':'tests/test_example.py','outcome':'Fail'})
    assert core.metrics(core.list_issues())['coverage_percent']==0

def test_invalid_evidence():
    a=issue()
    with pytest.raises(ValueError):core.add_evidence(a['id'],{'kind':'Test','reference':'','outcome':'Pass'})

def test_audit_log():
    a=issue();core.update_issue(a['id'],{'priority':'High'});assert len(core.activities(a['id']))==2

def test_triage_critical():
    assert core.triage('A security breach caused data loss')['priority']=='Critical'

def test_triage_high():
    assert core.triage('Missing records in invoice import')['priority']=='High'

def test_triage_low():
    assert core.triage('Update website heading')['priority']=='Low'

def test_seed_idempotent():
    assert core.seed()==10;assert core.seed()==0;assert len(core.list_issues())==10

def test_api_flow():
    with TestClient(app) as c:
        assert c.get('/api/health').status_code==200
        res=c.post('/api/issues',json={'title':'API Test'});assert res.status_code==201
        iid=res.json()['id'];assert c.patch(f'/api/issues/{iid}',json={'status':'Done'}).json()['status']=='Done'
        assert c.get('/api/metrics').json()['done']==1
        assert c.get('/api/export.csv').status_code==200
        assert c.get('/').status_code==200

def test_api_reject_cycle():
    with TestClient(app) as c:
        a=c.post('/api/issues',json={'title':'A'}).json()['id'];b=c.post('/api/issues',json={'title':'B'}).json()['id']
        assert c.post(f'/api/issues/{b}/dependencies',json={'depends_on':a}).status_code==200
        assert c.post(f'/api/issues/{a}/dependencies',json={'depends_on':b}).status_code==400

def test_script_and_styles():
    with TestClient(app) as c:
        assert c.get('/app.js').status_code==200;assert c.get('/style.css').status_code==200
