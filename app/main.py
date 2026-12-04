import hashlib
import json
import os
import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from .db import Database, now, audit, insert_draft, serialize
from .models import Draft, Login, Transition, Registration, Incoming, Question, Proposal, Confirmation
from .docx_tools import build_docx, inspect_docx, LABEL, ConfidentialDocument
from .workflow import get_document, transition, register, register_incoming, run_reminders
from .rag import Retriever
from . import agent, llm

ROOT=Path(__file__).resolve().parents[1]

def create_app(db_path=None):
    db=Database(db_path or os.getenv('APP_DB',str(ROOT/'runtime/vanthu.sqlite3')))
    @asynccontextmanager
    async def lifespan(app):
        yield
    app=FastAPI(title='Văn Thư AI | CK11',version='1.0.0',lifespan=lifespan,
                description='Trợ lý soạn thảo, kiểm tra và trình duyệt. Không ký hoặc phát hành văn bản.')
    app.state.db=db
    origins=os.getenv('ALLOWED_ORIGINS','http://127.0.0.1:8000,http://localhost:8000').split(',')
    if '*' in origins: raise RuntimeError('ALLOWED_ORIGINS không được dùng *')
    demo=os.getenv('DEMO_MODE','true').lower()=='true'
    app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=True,
                       allow_methods=['GET','POST','PUT'],allow_headers=['Content-Type'])

    @app.middleware('http')
    async def boundaries(request,call_next):
        if request.method in ('POST','PUT','DELETE','PATCH'):
            origin=request.headers.get('origin')
            if origin and origin not in origins: return JSONResponse({'detail':'Nguồn yêu cầu không được phép'},403)
            if request.headers.get('sec-fetch-site')=='cross-site': return JSONResponse({'detail':'Yêu cầu chéo trang bị chặn'},403)
        response=await call_next(request)
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['X-Frame-Options']='DENY'
        response.headers['Referrer-Policy']='same-origin'
        if request.url.path.startswith('/api/'):
            response.headers['Cache-Control']='no-store'
        return response

    def user(request):
        token=request.cookies.get('session','')
        with db.connect() as c:
            row=c.execute('SELECT user_id,role FROM sessions WHERE token_hash=? AND expires_at>?',
               (agent.digest(token),time.time())).fetchone()
        if row is None: raise HTTPException(401,'Vui lòng đăng nhập')
        return dict(row)

    def require(request,*roles):
        u=user(request)
        if u['role'] not in roles: raise HTTPException(403,'Vai trò không có quyền thao tác')
        return u

    def session(role):
        token=secrets.token_urlsafe(32)
        with db.connect(write=True) as c:
            c.execute('DELETE FROM sessions WHERE expires_at<?',(time.time(),))
            c.execute('INSERT INTO sessions VALUES(?,?,?,?)',(agent.digest(token),role,role,time.time()+28800))
            audit(c,role,'auth.login')
        response=JSONResponse({'user_id':role,'role':role,'demo':demo})
        response.set_cookie('session',token,httponly=True,samesite='strict',max_age=28800,
                            secure=os.getenv('SESSION_SECURE','false').lower()=='true')
        return response

    @app.get('/api/health')
    def health(): return {'status':'ok','version':'1.0.0','demo':demo,'llm_mode':os.getenv('LLM_MODE','auto')}

    @app.post('/api/auth/demo')
    def demo_login(body:Login):
        if not demo: raise HTTPException(403,'Đã tắt đăng nhập mô phỏng')
        return session(body.role)

    @app.post('/api/auth/login')
    def login(body:Login):
        expected=os.getenv(body.role.upper()+'_PASSWORD','')
        if not expected or not secrets.compare_digest(expected,body.password): raise HTTPException(401,'Thông tin đăng nhập không đúng')
        return session(body.role)

    @app.get('/api/auth/me')
    def me(request:Request): return user(request)

    @app.post('/api/auth/logout')
    def logout(request:Request):
        with db.connect(write=True) as c: c.execute('DELETE FROM sessions WHERE token_hash=?',(agent.digest(request.cookies.get('session','')),))
        r=JSONResponse({'ok':True}); r.delete_cookie('session'); return r

    @app.get('/api/documents')
    def documents(request:Request):
        user(request)
        with db.connect() as c: return [serialize(r) for r in c.execute('SELECT * FROM documents ORDER BY id DESC LIMIT 500')]

    @app.post('/api/documents',status_code=201)
    def create_document(body:Draft,request:Request):
        u=require(request,'editor')
        with db.connect(write=True) as c:
            i=insert_draft(c,body.model_dump(mode='json'),u['user_id'])
            return get_document(c,i)

    @app.get('/api/documents/{doc_id}')
    def document(doc_id:int,request:Request):
        user(request)
        with db.connect() as c: return get_document(c,doc_id)

    @app.put('/api/documents/{doc_id}')
    def edit_document(doc_id:int,body:Draft,request:Request):
        u=require(request,'editor')
        with db.connect(write=True) as c:
            d=get_document(c,doc_id)
            if d['owner']!=u['user_id']: raise HTTPException(403,'Không phải người soạn')
            if d['status']!='draft': raise HTTPException(409,'Chỉ sửa văn bản ở bước dự thảo')
            c.execute('UPDATE documents SET kind=?,title=?,payload=?,updated_at=? WHERE id=?',
                (body.kind,body.title,body.model_dump_json(),now(),doc_id))
            audit(c,u['user_id'],'draft.edit',doc_id)
            return get_document(c,doc_id)

    @app.post('/api/documents/{doc_id}/transition')
    def move(doc_id:int,body:Transition,request:Request):
        return transition(db,doc_id,body.action,user(request),body.note)

    @app.get('/api/documents/{doc_id}/download')
    def download(doc_id:int,request:Request):
        user(request)
        with db.connect() as c: d=get_document(c,doc_id)
        return Response(build_docx(d['payload']),media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
          headers={'Content-Disposition':f'attachment; filename="du-thao-{doc_id}.docx"'})

    @app.post('/api/drafts/generate')
    def generate(body:Draft,request:Request):
        u=require(request,'editor')
        result=llm.generate(body.model_dump(mode='json'))
        with db.connect(write=True) as c:
            audit(c,u['user_id'],'draft.generate',detail=f"mode={result['mode']};prompt_eval_count={result.get('prompt_eval_count',0)}")
        return {**result,'label':LABEL}

    @app.post('/api/drafts/compare')
    def compare(body:Draft,request:Request):
        u=user(request)
        with db.connect() as c:
            existing=[serialize(r) for r in c.execute('SELECT * FROM documents ORDER BY id DESC LIMIT 200')]
        result=Retriever().compare_draft(body.model_dump(mode='json'),existing)
        with db.connect(write=True) as c:
            audit(c,u['user_id'],'draft.compare',detail=f"conflicts={result['conflict_count']}")
        return result

    @app.post('/api/check')
    async def check(request:Request,file:UploadFile=File(...)):
        u=user(request)
        if not (file.filename or '').lower().endswith('.docx'): raise HTTPException(422,'Chỉ nhận tệp .docx')
        raw=await file.read(5*1024*1024+1)
        await file.close()
        if len(raw)>5*1024*1024: raise HTTPException(413,'Giới hạn 5 MiB mỗi tệp')
        try: result=inspect_docx(raw)
        except ConfidentialDocument as e:
            with db.connect(write=True) as c: audit(c,u['user_id'],'docx.refused',detail='classification mark; file not retained')
            raise HTTPException(422,str(e)) from e
        except ValueError as e: raise HTTPException(422,str(e)) from e
        with db.connect(write=True) as c:
            c.execute('INSERT INTO checks(at,issue_count) VALUES(?,?)',(now(),result['issue_count']))
            audit(c,u['user_id'],'docx.check',detail=f"issues={result['issue_count']}; file not retained")
        return result

    @app.post('/api/rag/ask')
    def ask(body:Question,request:Request):
        user(request); return Retriever().ask(body.question)

    @app.get('/api/knowledge')
    def knowledge(request:Request):
        user(request); return Retriever().chunks

    @app.post('/api/agent/propose')
    def proposal(body:Proposal,request:Request):
        return agent.propose(db,body.request,body.draft.model_dump(mode='json'),user(request))

    @app.post('/api/agent/confirm',status_code=201)
    def confirmation(body:Confirmation,request:Request):
        return agent.confirm(db,body.token,body.confirmed,user(request))

    @app.post('/api/registry')
    def registration(body:Registration,request:Request):
        return register(db,body.document_id,body.direction,user(request))

    @app.post('/api/registry/incoming',status_code=201,responses={200:{'description':'Đã có trong sổ: trả lại số đến đã cấp'}})
    def incoming(body:Incoming,request:Request):
        row,created=register_incoming(db,body.model_dump(mode='json'),user(request))
        return JSONResponse(row,status_code=201 if created else 200)

    @app.get('/api/registry')
    def registry(request:Request):
        user(request)
        with db.connect() as c:
            return [dict(x) for x in c.execute(
              'SELECT r.id,r.year,r.direction,r.number,r.created_at,r.document_id,d.title,d.kind,'
              ' NULL AS sender,NULL AS original_number,NULL AS issued_on,NULL AS received_on'
              ' FROM registry r JOIN documents d ON r.document_id=d.id'
              " UNION ALL SELECT i.id,i.year,'incoming',i.number,i.created_at,NULL,i.subject,NULL,"
              ' i.sender,i.original_number,i.issued_on,i.received_on FROM incoming_documents i'
              ' ORDER BY created_at DESC LIMIT 500')]

    @app.post('/api/automation/run')
    def automation(request:Request):
        require(request,'clerk'); return run_reminders(db)

    @app.get('/api/queue')
    def queue(request:Request):
        user(request)
        with db.connect() as c: return [dict(x) for x in c.execute('SELECT * FROM queue ORDER BY id DESC LIMIT 500')]

    @app.get('/api/audit')
    def logs(request:Request):
        user(request)
        with db.connect() as c: return [dict(x) for x in c.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 200')]

    @app.get('/api/stats')
    def stats(request:Request):
        user(request)
        with db.connect() as c:
            rows=c.execute('SELECT status,COUNT(*) AS n FROM documents GROUP BY status').fetchall()
            checks=c.execute('SELECT COUNT(*) AS n,COALESCE(SUM(issue_count),0) AS issues,COALESCE(SUM(issue_count=0),0) AS passed FROM checks').fetchone()
            return {'by_status':[dict(x) for x in rows],'total':sum(x['n'] for x in rows),'checks':dict(checks),
                    'registered':c.execute('SELECT (SELECT COUNT(*) FROM registry)+(SELECT COUNT(*) FROM incoming_documents)').fetchone()[0],
                    'pending':c.execute("SELECT COUNT(*) FROM documents WHERE status IN ('submitted','reviewed')").fetchone()[0]}

    @app.get('/api/samples')
    def samples(request:Request):
        user(request)
        path=ROOT/'data/manifest.json'
        return json.loads(path.read_text(encoding='utf-8')) if path.exists() else []

    @app.get('/api/samples/{name}')
    def sample(name:str,request:Request):
        user(request)
        if not __import__('re').fullmatch(r'VB\d{3}\.docx',name): raise HTTPException(404,'Không tìm thấy mẫu')
        path=ROOT/'data/samples'/name
        if not path.exists(): raise HTTPException(404,'Chạy script sinh dữ liệu trước')
        return FileResponse(path,filename=name)

    @app.get('/')
    def index(): return FileResponse(ROOT/'web/index.html')

    if (ROOT/'web').exists(): app.mount('/web',StaticFiles(directory=ROOT/'web'),name='web')
    return app

app=create_app()
