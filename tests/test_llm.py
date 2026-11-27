import httpx
from app.llm import generate

def test_offline_never_calls_model(monkeypatch,payload):
    def forbidden(*a,**kw):raise AssertionError('Network call in offline mode')
    monkeypatch.setenv('LLM_MODE','offline');monkeypatch.setattr(httpx,'post',forbidden)
    res=generate(payload)
    assert res['mode']=='template' and res['prompt_eval_count']==0

def test_timeout_keeps_original_body(monkeypatch,payload):
    def timeout(*a,**kw):raise httpx.ReadTimeout('simulated timeout')
    monkeypatch.setenv('LLM_MODE','auto');monkeypatch.setattr(httpx,'post',timeout)
    result=generate(payload)
    assert result['mode']=='template' and result['body']==payload['body']

def test_local_prompt_contract_and_cpu_option(monkeypatch,payload):
    def response(url,**kw):
        assert url.endswith('/api/chat')
        assert kw['json']['options']['temperature']==0
        assert kw['json']['options']['num_gpu']==0
        system=kw['json']['messages'][0]['content']
        assert all(s in system for s in ['VAI TRÒ','NGUỒN','ĐỊNH DẠNG','LỐI RA'])
        return httpx.Response(200,json={'message':{'content':'Dự thảo được đề xuất.'},'prompt_eval_count':142,'eval_count':28},request=httpx.Request('POST',url))
    monkeypatch.setenv('LLM_MODE','auto');monkeypatch.setenv('OLLAMA_FORCE_CPU','true')
    monkeypatch.setattr(httpx,'post',response)
    res=generate(payload)
    assert res['mode']=='ollama' and res['prompt_eval_count']==142
