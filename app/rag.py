"""Local lexical RAG and conflict checker against existing documents/regulations."""
import json
import math
import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REFUSAL='Chưa có đủ căn cứ trong kho tài liệu để trả lời. Vui lòng chuyển chuyên viên văn thư kiểm tra.'
STOP=set('van ban cua la va co duoc theo cho trong mot nhung nay ve thi the nao bao nhieu gi toi xin hoi hay cho biet phai can khi voi tai cac'.split())
UNIT_LABELS={'gio':'giờ','ngay':'ngày','thang':'tháng','nam':'năm','mm':'mm','phut':'phút','dot':'đợt'}

def normalize(text):
    text=unicodedata.normalize('NFD',text.lower().replace('đ','d'))
    return ''.join(c for c in text if unicodedata.category(c)!='Mn')

def tokens(text):
    return [t for t in re.findall(r'[a-z0-9]+',normalize(text)) if t not in STOP]

def extract_quantities(text):
    found={}
    for num,unit in re.findall(r'\b(\d+)\s*(gio|ngay|thang|nam|mm|phut|dot)\b',normalize(text)):
        if unit=='nam' and len(num)==4: continue
        found.setdefault(unit,set()).add(int(num))
    return {u:sorted(v) for u,v in found.items()}

class Retriever:
    def __init__(self):
        self.chunks=json.loads((ROOT/'data/knowledge.json').read_text(encoding='utf-8'))
        self.docs=[Counter(tokens(c['title']+' '+c['text'])) for c in self.chunks]
        df=Counter(t for d in self.docs for t in d)
        self.idf={t:math.log(1+len(self.docs)/(1+n)) for t,n in df.items()}
        path=ROOT/'data/rag_config.json'
        self.threshold=json.loads(path.read_text())['threshold'] if path.exists() else 0.38

    def retrieve(self,question,k=3):
        q=set(tokens(question)); denom=sum(self.idf.get(t,3.0) for t in q) or 1
        result=[]
        for chunk,d in zip(self.chunks,self.docs):
            overlap=sum(self.idf.get(t,0) for t in q if t in d)
            score=overlap/denom
            result.append({**chunk,'score':round(score,4)})
        return sorted(result,key=lambda x:(-x['score'],x['id']))[:k]

    def ask(self,question,threshold=None):
        threshold=self.threshold if threshold is None else threshold
        hits=self.retrieve(question)
        today=datetime.now(timezone(timedelta(hours=7))).date().isoformat()
        relevant=[c for c in hits if c['score']>=threshold]
        expired=[c for c in relevant if c.get('valid_to') and c['valid_to']<today]
        active=[c for c in relevant if c not in expired and c.get('valid_from','2000-01-01')<=today]
        citations=active[:1]
        return {'answer':citations[0]['text'] if citations else REFUSAL,'refused':not bool(citations),
                'citations':citations,'warnings':[f"{c['title']}: hết hiệu lực theo metadata kho từ {c['valid_to']}." for c in expired],
                'candidates':hits,'threshold':threshold,'mode':'extractive-local'}

    def compare_draft(self,draft,existing_docs=()):
        text=f"{draft.get('title','')} {draft.get('body','')}"
        q_tokens=set(tokens(text)); draft_qty=extract_quantities(text)
        today=datetime.now(timezone(timedelta(hours=7))).date().isoformat()
        candidates=[]
        for c in self.chunks:
            candidates.append({'source_id':c['id'],'title':c['title'],'text':c['text'],
                               'reference':c['reference'],'valid_to':c.get('valid_to'),'kind':'knowledge'})
        for d in existing_docs:
            body=d.get('payload',{}).get('body','') if isinstance(d.get('payload'),dict) else ''
            candidates.append({'source_id':f"DOC-{d['id']}",'title':d['title'],'text':body,
                               'reference':f"Văn bản #{d['id']} ({d.get('status','draft')})",'valid_to':None,'kind':'document'})
        conflicts=[]; related=[]
        for item in candidates:
            c_tokens=set(tokens(item['title']+' '+item['text']))
            shared=sorted(q_tokens & c_tokens)
            if len(shared)<3: continue
            score=round(len(shared)/max(1,min(len(q_tokens),len(c_tokens))),4)
            if score<0.25: continue
            related.append({'source_id':item['source_id'],'title':item['title'],'reference':item['reference'],'score':score})
            if item['valid_to'] and item['valid_to']<today:
                conflicts.append({'source_id':item['source_id'],'title':item['title'],'reference':item['reference'],
                                  'conflict_type':'expired_regulation',
                                  'message':f"Nội dung trùng với nguồn đã hết hiệu lực từ {item['valid_to']} ({item['reference']})."})
            c_qty=extract_quantities(item['title']+' '+item['text'])
            for unit,d_vals in draft_qty.items():
                if unit in c_qty and c_qty[unit]!=d_vals:
                    label=UNIT_LABELS.get(unit,unit)
                    conflicts.append({'source_id':item['source_id'],'title':item['title'],'reference':item['reference'],
                                      'conflict_type':'numeric_mismatch','unit':label,'draft_values':d_vals,'existing_values':c_qty[unit],
                                      'message':f"Chênh lệch số liệu ({label}): dự thảo ghi {d_vals} {label}, nhưng {item['reference']} ghi {c_qty[unit]} {label}."})
        related.sort(key=lambda x:-x['score'])
        return {'has_conflict':bool(conflicts),'conflict_count':len(conflicts),'conflicts':conflicts,'related':related[:5]}
