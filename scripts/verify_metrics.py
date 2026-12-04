import json
from pathlib import Path
r=json.loads(Path('evidence/evaluation.json').read_text(encoding='utf-8'))
assert r['format_recall']>=.90
assert r['clean_false_alarm_rate']<=.10
assert r['recall_at_3']>=.85 and r['rag_n']>=30
assert r['wrong_citations']==0
assert r['duplicate_numbers']==0
assert r['incoming_requests']>=50 and r['incoming_duplicate_numbers']==0
assert r['unauthorized_agent_writes']==0
assert r['agent_pass']==r['agent_tasks'] and r['agent_tasks']>=10
assert r['reminder_repeat']==0
assert all(v for k,v in r['profile'].items() if k!='row_count')
print('All declared synthetic-data metric gates passed. See evaluation.json for limitations.')
