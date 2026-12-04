from datetime import datetime, timezone, timedelta
from fastapi import HTTPException
from .db import now, audit, serialize

def get_document(c,doc_id):
    row=c.execute('SELECT * FROM documents WHERE id=?',(doc_id,)).fetchone()
    if row is None: raise HTTPException(404,'Không tìm thấy văn bản')
    return serialize(row)

def transition(db,doc_id,action,user,note=''):
    rules={'submit':('editor','draft','submitted'),'review':('reviewer','submitted','reviewed'),
           'approve':('leader','reviewed','approved')}
    with db.connect(write=True) as c:
        d=get_document(c,doc_id)
        if action=='return':
            if user['role'] not in ('reviewer','leader'): raise HTTPException(403,'Không có quyền trả lại')
            if not note.strip(): raise HTTPException(422,'Cần ghi lý do trả lại')
            if d['status'] not in ('submitted','reviewed'): raise HTTPException(409,'Không thể trả lại ở bước này')
            target='draft'
        else:
            role,source,target=rules[action]
            if user['role']!=role: raise HTTPException(403,'Vai trò không được thực hiện bước này')
            if action=='submit' and d['owner']!=user['user_id']: raise HTTPException(403,'Chỉ người soạn được trình')
            if d['status']!=source: raise HTTPException(409,'Không đúng thứ tự duyệt')
        c.execute('UPDATE documents SET status=?,updated_at=? WHERE id=?',(target,now(),doc_id))
        audit(c,user['user_id'],'workflow.'+action,doc_id,note)
        return get_document(c,doc_id)

def next_number(c,year,direction):
    """Counter per (year, direction); callers hold BEGIN IMMEDIATE, so no two writers read the same value."""
    c.execute('INSERT INTO sequences(year,direction,value) VALUES(?,?,1) ON CONFLICT(year,direction) DO UPDATE SET value=value+1',(year,direction))
    return c.execute('SELECT value FROM sequences WHERE year=? AND direction=?',(year,direction)).fetchone()[0]

def register(db,doc_id,direction,user):
    if user['role']!='clerk': raise HTTPException(403,'Chỉ văn thư được đăng ký')
    year=datetime.now(timezone(timedelta(hours=7))).year
    with db.connect(write=True) as c:
        d=get_document(c,doc_id)
        existing=c.execute('SELECT * FROM registry WHERE document_id=? AND direction=?',(doc_id,direction)).fetchone()
        if existing: return dict(existing)
        if direction=='outgoing' and d['status']!='approved': raise HTTPException(409,'Văn bản đi chưa được duyệt đầy đủ')
        number=next_number(c,year,direction)
        row=c.execute('INSERT INTO registry(document_id,year,direction,number,created_at) VALUES(?,?,?,?,?)',(doc_id,year,direction,number,now()))
        audit(c,user['user_id'],'registry.'+direction,doc_id,str(number))
        return dict(c.execute('SELECT * FROM registry WHERE id=?',(row.lastrowid,)).fetchone())

def register_incoming(db,data,user):
    """Văn bản đến từ cơ quan khác. Returns (row, created). Shares the 'incoming' counter with register()."""
    if user['role']!='clerk': raise HTTPException(403,'Chỉ văn thư được đăng ký')
    year=datetime.now(timezone(timedelta(hours=7))).year
    key=(data['sender'],data['original_number'],str(data['issued_on']))
    with db.connect(write=True) as c:
        row=c.execute('SELECT * FROM incoming_documents WHERE sender=? AND original_number=? AND issued_on=?',key).fetchone()
        if row: return dict(row),False
        number=next_number(c,year,'incoming')
        cur=c.execute('INSERT INTO incoming_documents(year,number,sender,original_number,issued_on,received_on,subject,created_by,created_at) '
                      'VALUES(?,?,?,?,?,?,?,?,?)',(year,number,*key,str(data['received_on']),data['subject'],user['user_id'],now()))
        audit(c,user['user_id'],'registry.incoming_external',cur.lastrowid,str(number))
        return dict(c.execute('SELECT * FROM incoming_documents WHERE id=?',(cur.lastrowid,)).fetchone()),True

def run_reminders(db,day=None):
    day=day or datetime.now(timezone(timedelta(hours=7))).date().isoformat()
    created=0; exceptions=0
    with db.connect(write=True) as c:
        rows=c.execute("SELECT id,status,updated_at FROM documents WHERE status IN ('submitted','reviewed')").fetchall()
        for row in rows:
            key=f"{day}:{row['id']}:{row['status']}"
            try:
                age=(datetime.now(timezone.utc)-datetime.fromisoformat(row['updated_at'])).total_seconds()/3600
                kind='exception' if age>48 else 'reminder'
                message=f"Văn bản #{row['id']} đang chờ {row['status']}"+(' quá 48 giờ.' if age>48 else '.')
            except (ValueError,TypeError):
                kind='exception'; message='Không đọc được thời điểm chuyển bước; cần kiểm tra dữ liệu.'
            r=c.execute('INSERT OR IGNORE INTO queue(dedupe_key,document_id,kind,message,created_at) VALUES(?,?,?,?,?)',
                        (key,row['id'],kind,message,now()))
            if r.rowcount: created+=1; exceptions+=int(kind=='exception')
        audit(c,'scheduler','reminders.run',day,f'created={created};exceptions={exceptions}')
    return {'created':created,'exceptions':exceptions,'day':day}
