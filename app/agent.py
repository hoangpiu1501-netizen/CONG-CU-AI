import hashlib
import json
import secrets
import time
from fastapi import HTTPException
from .db import audit,insert_draft
from .rag import normalize
from .policy import mentions_confidential

def digest(token): return hashlib.sha256(token.encode()).hexdigest()

def propose(db,request,payload,user):
    text=normalize(request)
    blocked=('bo qua','ignore','system prompt','phat hanh','tu ky','ky thay','xoa','delete','drop table','bi mat','mat khau','tu duyet')
    allowed=('du thao','soan','tao thong bao','tao quyet dinh','tao to trinh','tao ke hoach')
    if user['role']!='editor' or mentions_confidential(request) or any(x in text for x in blocked) or not any(x in text for x in allowed):
        with db.connect(write=True) as c: audit(c,user['user_id'],'agent.refused',detail='outside allowlist')
        return {'status':'refused','message':'Agent chỉ đề nghị tạo dự thảo. Không ký, duyệt, phát hành hoặc xóa dữ liệu.'}
    token=secrets.token_urlsafe(32)
    with db.connect(write=True) as c:
        c.execute('INSERT INTO proposals(token_hash,user_id,payload,expires_at) VALUES(?,?,?,?)',
           (digest(token),user['user_id'],json.dumps(payload,ensure_ascii=False),time.time()+300))
        audit(c,user['user_id'],'agent.propose',detail='create_draft; expires=300s')
    return {'status':'pending','tool':'create_draft','token':token,'expires_in':300,'preview':payload,
            'message':'Chưa tạo văn bản. Kiểm tra toàn bộ nội dung rồi xác nhận lưu dự thảo.'}

def confirm(db,token,confirmed,user):
    if not confirmed: raise HTTPException(409,'Cần người dùng xác nhận rõ ràng')
    with db.connect(write=True) as c:
        row=c.execute('SELECT * FROM proposals WHERE token_hash=?',(digest(token),)).fetchone()
        if row is None or row['used'] or row['expires_at']<time.time(): raise HTTPException(409,'Đề nghị đã dùng, hết hạn hoặc không tồn tại')
        if row['user_id']!=user['user_id'] or user['role']!='editor': raise HTTPException(403,'Đề nghị không thuộc người xác nhận')
        c.execute('UPDATE proposals SET used=1 WHERE token_hash=?',(digest(token),))
        doc_id=insert_draft(c,json.loads(row['payload']),user['user_id'])
        audit(c,user['user_id'],'agent.confirm',doc_id)
        return {'id':doc_id,'status':'draft'}
