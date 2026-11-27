"""Live-model smoke evidence. Does not certify generated content quality."""
import json
import os
import time
from pathlib import Path
from app.llm import generate

if __name__=='__main__':
    payload={'kind':'notice','title':'Tập huấn văn thư','agency':'ĐƠN VỊ MÔ PHỎNG',
             'date':'2026-11-27','location':'Hà Nội','recipient':'Các đơn vị','signer':'HIỆU TRƯỞNG',
             'body':'Thông báo: tổ chức tập huấn văn thư vào ngày 02 tháng 12 năm 2026 tại phòng A. Đề nghị các đơn vị cử đại diện tham dự.'}
    started=time.perf_counter();result=generate(payload)
    report={'model':os.getenv('OLLAMA_MODEL','qwen2.5:3b'),'url':os.getenv('OLLAMA_URL','http://127.0.0.1:11434'),
      'temperature':0,'force_cpu':os.getenv('OLLAMA_FORCE_CPU','false'),'elapsed_seconds':round(time.perf_counter()-started,3),'result':result,
      'live_call_succeeded':result['mode']=='ollama','scope':'One synthetic request, smoke test only; no quality or factual-accuracy claim.'}
    Path('evidence/ollama_probe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='result'},indent=2))
    if not report['live_call_succeeded']:raise SystemExit('Model not available; fallback was recorded, not counted as live success.')
