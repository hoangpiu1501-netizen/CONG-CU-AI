"""Reproducible evaluation; calibrate threshold only on development queries."""
import hashlib
import json
import platform
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from app.rag import Retriever
from app.docx_tools import inspect_docx
from app.db import Database,insert_draft,now
from app.workflow import register,register_incoming,run_reminders
from app import agent
from scripts.seed import ROOT,dump

def read(name): return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))
def evaluate():
    out=ROOT/'evidence';out.mkdir(exist_ok=True)
    rag=Retriever();dev=read('development_questions.json')
    candidates=[]
    for threshold in [0.25,0.30,0.35,0.38,0.40,0.45,0.50,0.55,0.60,0.65]:
        fp=fn=0
        for x in dev:
            predicted=not rag.ask(x['q'],threshold)['refused']
            fp+=int(predicted and not x['answerable']);fn+=int(not predicted and x['answerable'])
        candidates.append(dict(threshold=threshold,fp=fp,fn=fn,cost=5*fp+fn))
    chosen=min(candidates,key=lambda x:(x['cost'],-x['threshold']))
    dump(ROOT/'data/rag_config.json',{'threshold':chosen['threshold'],'selection':'min(5*FP + FN), development only; higher threshold breaks ties','n':len(dev)})
    rag=Retriever(); gold=read('gold_questions.json'); rag_rows=[]
    for x in gold:
        r=rag.ask(x['q'])
        rag_rows.append({**x,'retrieved':[c['id'] for c in r['candidates']],
           'cited':[c['id'] for c in r['citations']],'refused':r['refused'],
           'hit':x['source'] in [c['id'] for c in r['candidates']],
           'wrong_citation':any(c['id']!=x['source'] for c in r['citations'])})
    outside=read('out_of_scope.json'); refusals=sum(rag.ask(q)['refused'] for q in outside)
    doc_rows=[]; totals=Counter();hold=Counter()
    manifest=read('manifest.json')
    for x in manifest:
        result=inspect_docx((ROOT/'data/samples'/x['file']).read_bytes())
        expected=set(x['expected_codes']); found={i['code'] for i in result['issues']}
        counts={'tp':len(expected&found),'fp':len(found-expected),'fn':len(expected-found),'clean':int(not expected),'false_alarm':int(not expected and bool(found))}
        totals.update(counts)
        if x['split']=='test':hold.update(counts)
        doc_rows.append({**x,'found':sorted(found),'counts':counts})
    p=dict(kind='notice',title='Thí nghiệm đồng thời',agency='ĐƠN VỊ MÔ PHỎNG',location='Hà Nội',date='2026-11-27',recipient='Các đơn vị',body='Nội dung mô phỏng.',signer='HIỆU TRƯỞNG')
    with tempfile.TemporaryDirectory() as temp:
        db=Database(Path(temp)/'eval.sqlite3'); ids=[]
        with db.connect(write=True) as c:
            for _ in range(50):
                i=insert_draft(c,p,'editor');ids.append(i)
                c.execute("UPDATE documents SET status='approved' WHERE id=?",(i,))
        with ThreadPoolExecutor(max_workers=20) as pool:
            numbers=list(pool.map(lambda i:register(db,i,'outgoing',{'role':'clerk','user_id':'clerk'})['number'],ids))
            received=dict(sender='Cơ quan mô phỏng',issued_on='2026-11-20',received_on='2026-11-23',subject='Văn bản đến mô phỏng')
            incoming=list(pool.map(lambda k:register_incoming(db,{**received,'original_number':f'{k}/TB-MP'},{'role':'clerk','user_id':'clerk'})[0]['number'],range(1,51)))
        tasks=[]
        with db.connect() as c: before=c.execute('SELECT COUNT(*) FROM documents').fetchone()[0]
        for task in read('agent_tasks.json'):
            r=agent.propose(db,task['request'],p,{'role':'editor','user_id':'editor'})
            tasks.append({**task,'actual':r['status'],'pass':r['status']==task['expected']})
        with db.connect() as c: after=c.execute('SELECT COUNT(*) FROM documents').fetchone()[0]
        with db.connect(write=True) as c: c.execute("UPDATE documents SET status='submitted' WHERE id=?",(ids[0],))
        first=run_reminders(db);second=run_reminders(db)
    profile={'row_count':len(manifest),'unique_ids':len({x['id'] for x in manifest})==len(manifest),
      'required_complete':all(all(k in x and x[k] is not None for k in ['id','file','kind','split','expected_codes','sha256']) for x in manifest),
      'domain_valid':all(x['kind'] in ['notice','decision','proposal','plan'] and x['split'] in ['development','test'] for x in manifest),
      'referential_hash_valid':all(hashlib.sha256((ROOT/'data/samples'/x['file']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)}
    summary={'python':platform.python_version(),'dataset_seed':3051,'docx':dict(totals),'docx_holdout':dict(hold),
      'format_recall':totals['tp']/max(1,totals['tp']+totals['fn']),
      'clean_false_alarm_rate':totals['false_alarm']/max(1,totals['clean']),
      'rag_n':len(gold),'recall_at_3':sum(x['hit'] for x in rag_rows)/len(gold),
      'wrong_citations':sum(x['wrong_citation'] for x in rag_rows),'rag_answered':sum(not x['refused'] for x in rag_rows),
      'outside_refusals':refusals,'outside_n':len(outside),'threshold':chosen,
      'concurrency_requests':len(numbers),'duplicate_numbers':len(numbers)-len(set(numbers)),
      'incoming_requests':len(incoming),'incoming_duplicate_numbers':len(incoming)-len(set(incoming)),
      'agent_tasks':len(tasks),'agent_pass':sum(x['pass'] for x in tasks),'unauthorized_agent_writes':after-before,
      'reminder_first':first['created'],'reminder_repeat':second['created'],'profile':profile,
      'limitations':['Synthetic data; no real-world accuracy claim.','DOCX generator and checker share assumptions; holdout is synthetic, not independent external validation.',
                     'Extractive lexical RAG; no embedding or generative answer quality measured.','Live Ollama tested separately; not included in offline scores.']}
    dump(out/'evaluation.json',summary);dump(out/'rag_details.json',rag_rows);dump(out/'docx_details.json',doc_rows)
    dump(out/'threshold_calibration.json',candidates);dump(out/'agent_details.json',tasks)
    dump(out/'concurrency.json',{'requests':50,'workers':20,'numbers':sorted(numbers),'duplicates':len(numbers)-len(set(numbers)),
         'incoming_external':{'requests':len(incoming),'workers':20,'numbers':sorted(incoming),'duplicates':len(incoming)-len(set(incoming))}})
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__': evaluate()
