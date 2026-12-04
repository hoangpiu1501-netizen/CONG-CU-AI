import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS documents(
 id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('decision','notice','proposal','plan')),
 title TEXT NOT NULL CHECK(length(trim(title))>0), payload TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','submitted','reviewed','approved')),
 owner TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sequences(
 year INTEGER NOT NULL CHECK(year BETWEEN 2000 AND 2200), direction TEXT NOT NULL CHECK(direction IN ('incoming','outgoing')),
 value INTEGER NOT NULL CHECK(value>0), PRIMARY KEY(year,direction));
CREATE TABLE IF NOT EXISTS registry(
 id INTEGER PRIMARY KEY, document_id INTEGER NOT NULL REFERENCES documents(id), year INTEGER NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('incoming','outgoing')), number INTEGER NOT NULL CHECK(number>0),
 created_at TEXT NOT NULL, UNIQUE(year,direction,number), UNIQUE(document_id,direction));
CREATE TABLE IF NOT EXISTS incoming_documents(
 id INTEGER PRIMARY KEY, year INTEGER NOT NULL CHECK(year BETWEEN 2000 AND 2200), number INTEGER NOT NULL CHECK(number>0),
 sender TEXT NOT NULL CHECK(length(trim(sender))>0), original_number TEXT NOT NULL CHECK(length(trim(original_number))>0),
 issued_on TEXT NOT NULL, received_on TEXT NOT NULL CHECK(received_on>=issued_on),
 subject TEXT NOT NULL CHECK(length(trim(subject))>0), created_by TEXT NOT NULL, created_at TEXT NOT NULL,
 UNIQUE(year,number), UNIQUE(sender,original_number,issued_on));
CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, role TEXT NOT NULL,
 expires_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS proposals(token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, payload TEXT NOT NULL,
 expires_at REAL NOT NULL, used INTEGER NOT NULL DEFAULT 0 CHECK(used IN (0,1)));
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, at TEXT NOT NULL, actor TEXT NOT NULL,
 action TEXT NOT NULL, entity TEXT NOT NULL, detail TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT,'audit append only'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT,'audit append only'); END;
CREATE TABLE IF NOT EXISTS queue(id INTEGER PRIMARY KEY, dedupe_key TEXT NOT NULL UNIQUE,
 document_id INTEGER REFERENCES documents(id), kind TEXT NOT NULL CHECK(kind IN ('reminder','exception')),
 message TEXT NOT NULL, created_at TEXT NOT NULL, resolved INTEGER NOT NULL DEFAULT 0 CHECK(resolved IN (0,1)));
CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY, at TEXT NOT NULL, issue_count INTEGER NOT NULL CHECK(issue_count>=0));
'''

def now():
    return datetime.now(timezone.utc).isoformat()

class Database:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as c:
            c.execute('PRAGMA journal_mode=WAL')
            c.executescript(SCHEMA)

    @contextmanager
    def connect(self,write=False):
        c=sqlite3.connect(self.path,timeout=30)
        c.row_factory=sqlite3.Row
        c.execute('PRAGMA foreign_keys=ON')
        try:
            if write: c.execute('BEGIN IMMEDIATE')
            yield c
            c.commit()
        except Exception:
            c.rollback()
            raise
        finally:
            c.close()

def audit(c,actor,action,entity='',detail=''):
    c.execute('INSERT INTO audit(at,actor,action,entity,detail) VALUES(?,?,?,?,?)',
              (now(),actor,action,str(entity),detail))

def insert_draft(c,payload,owner):
    at=now()
    r=c.execute('INSERT INTO documents(kind,title,payload,owner,created_at,updated_at) VALUES(?,?,?,?,?,?)',
       (payload['kind'],payload['title'],json.dumps(payload,ensure_ascii=False),owner,at,at))
    audit(c,owner,'draft.create',r.lastrowid)
    return r.lastrowid

def serialize(row):
    d=dict(row)
    if 'payload' in d: d['payload']=json.loads(d['payload'])
    return d
