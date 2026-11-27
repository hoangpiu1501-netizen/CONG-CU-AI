import time
import sqlite3
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
import pytest
from docx import Document
from docx.shared import Mm
from docx.enum.section import WD_SECTION_START
from app import agent
from app.db import Database,insert_draft,audit
from app.docx_tools import build_docx,inspect_docx
from app.workflow import register,run_reminders
from .conftest import login,draft,approve

def test_expired_confirmation_cannot_write(client,payload):
    login(client)
    p=client.post('/api/agent/propose',json={'request':'Tạo dự thảo','draft':payload}).json()
    with client.app.state.db.connect(write=True) as c:
        c.execute('UPDATE proposals SET expires_at=?',(time.time()-1,))
    assert client.post('/api/agent/confirm',json={'token':p['token'],'confirmed':True}).status_code==409
    assert client.get('/api/documents').json()==[]

def test_approved_content_cannot_be_changed(client,payload):
    i=draft(client,payload);approve(client,i);login(client)
    assert client.put(f'/api/documents/{i}',json={**payload,'body':'Changed after approval'}).status_code==409
    assert client.get(f'/api/documents/{i}').json()['payload']['body']==payload['body']

def test_return_requires_reason(client,payload):
    i=draft(client,payload)
    client.post(f'/api/documents/{i}/transition',json={'action':'submit'})
    login(client,'reviewer')
    assert client.post(f'/api/documents/{i}/transition',json={'action':'return','note':''}).status_code==422
    assert client.post(f'/api/documents/{i}/transition',json={'action':'return','note':'Cần kiểm lại ngày'}).json()['status']=='draft'

def test_audit_is_append_only(tmp_path):
    db=Database(tmp_path/'audit.db')
    with db.connect(write=True) as c: audit(c,'tester','test')
    with pytest.raises(sqlite3.IntegrityError):
        with db.connect(write=True) as c:c.execute('DELETE FROM audit')
    with pytest.raises(sqlite3.IntegrityError):
        with db.connect(write=True) as c:c.execute("UPDATE audit SET actor='someone'")

def test_concurrent_confirmation_creates_once(tmp_path,payload):
    db=Database(tmp_path/'confirm.db');u={'user_id':'editor','role':'editor'}
    p=agent.propose(db,'Tạo dự thảo',payload,u)
    def attempt(_):
        try:return agent.confirm(db,p['token'],True,u)['id']
        except Exception as e:
            assert getattr(e,'status_code',None)==409
            return None
    with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(attempt,range(16)))
    assert sum(x is not None for x in results)==1

def test_concurrent_registry_same_document_idempotent(tmp_path,payload):
    db=Database(tmp_path/'reg.db')
    with db.connect(write=True) as c:
        i=insert_draft(c,payload,'editor');c.execute("UPDATE documents SET status='approved' WHERE id=?",(i,))
    with ThreadPoolExecutor(max_workers=10) as pool:
        results=list(pool.map(lambda _:register(db,i,'outgoing',{'user_id':'clerk','role':'clerk'}),range(30)))
    assert len({x['id'] for x in results})==1
    with db.connect() as c:assert c.execute('SELECT value FROM sequences').fetchone()[0]==1

def test_second_section_margins_checked(payload):
    d=Document(BytesIO(build_docx(payload)));s=d.add_section(WD_SECTION_START.NEW_PAGE);s.right_margin=Mm(40)
    b=BytesIO();d.save(b)
    assert any(x['code']=='MARGIN_RIGHT' and x['location']=='Section 2' for x in inspect_docx(b.getvalue())['issues'])

def test_bad_timestamp_enters_exception_queue(tmp_path,payload):
    db=Database(tmp_path/'queue.db')
    with db.connect(write=True) as c:
        i=insert_draft(c,payload,'editor');c.execute("UPDATE documents SET status='submitted',updated_at='invalid' WHERE id=?",(i,))
    assert run_reminders(db)['exceptions']==1
    assert run_reminders(db)['created']==0

def test_database_rejects_invalid_state(tmp_path,payload):
    db=Database(tmp_path/'states.db')
    with pytest.raises(sqlite3.IntegrityError):
        with db.connect(write=True) as c:
            i=insert_draft(c,payload,'editor');c.execute("UPDATE documents SET status='published' WHERE id=?",(i,))

def test_title_sql_is_data(client,payload):
    i=draft(client,{**payload,'title':"'; DROP TABLE documents; --"})
    assert client.get(f'/api/documents/{i}').status_code==200
    assert len(client.get('/api/documents').json())==1

def test_compare_draft_detects_conflicts(client,payload):
    draft(client,{**payload,'title':'Quy định hạn duyệt hồ sơ văn thư nội bộ',
                  'body':'Hồ sơ trình duyệt chờ quá 48 giờ được chuyển vào hàng đợi ngoại lệ; dự thảo lưu tối đa 30 ngày.'})
    r=client.post('/api/drafts/compare',json={**payload,
        'title':'Quy định hạn duyệt hồ sơ văn thư nội bộ mới',
        'body':'Theo quy chế cũ 2024, hồ sơ trình duyệt chờ quá 72 giờ mới chuyển ngoại lệ và dự thảo lưu tối đa 60 ngày.'})
    assert r.status_code==200
    data=r.json()
    assert data['has_conflict'] is True
    assert data['conflict_count']>=1
    types={c['conflict_type'] for c in data['conflicts']}
    assert 'numeric_mismatch' in types or 'expired_regulation' in types

