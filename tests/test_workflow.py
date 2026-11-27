import pytest
from .conftest import login, draft, approve

def test_health(client):
    assert client.get('/api/health').json()['status'] == 'ok'

def test_anonymous_cannot_write(client, payload):
    assert client.post('/api/documents', json=payload).status_code == 401

def test_forged_role_is_not_authentication(client, payload):
    assert client.post('/api/documents', json=payload, headers={'X-Role':'leader'}).status_code == 401

@pytest.mark.parametrize('kind', ['decision','notice','proposal','plan'])
def test_four_drafts_are_labeled(client, payload, kind):
    login(client)
    r=client.post('/api/drafts/generate', json={**payload,'kind':kind})
    assert r.status_code == 200
    assert r.json()['mode'] == 'template'
    assert 'DỰ THẢO DO AI HỖ TRỢ' in r.json()['label']

def test_bad_kind_rejected(client, payload):
    login(client)
    assert client.post('/api/documents', json={**payload,'kind':'secret'}).status_code == 422

def test_blank_title_rejected(client, payload):
    login(client)
    assert client.post('/api/documents', json={**payload,'title':'   '}).status_code == 422

def test_wrong_role_cannot_review(client, payload):
    i=draft(client,payload)
    assert client.post(f'/api/documents/{i}/transition',json={'action':'review'}).status_code == 403

def test_cannot_skip_review(client, payload):
    i=draft(client,payload); login(client,'leader')
    assert client.post(f'/api/documents/{i}/transition',json={'action':'approve'}).status_code == 409

def test_approval_does_not_publish(client, payload):
    i=draft(client,payload); approve(client,i)
    assert client.get(f'/api/documents/{i}').json()['status'] == 'approved'
    assert client.post(f'/api/documents/{i}/transition',json={'action':'publish'}).status_code == 422

def test_repeat_submit_conflict(client, payload):
    i=draft(client,payload)
    url=f'/api/documents/{i}/transition'
    assert client.post(url,json={'action':'submit'}).status_code == 200
    assert client.post(url,json={'action':'submit'}).status_code == 409

def test_register_requires_approval(client, payload):
    i=draft(client,payload); login(client,'clerk')
    assert client.post('/api/registry',json={'document_id':i,'direction':'outgoing'}).status_code == 409

def test_registry_is_idempotent(client, payload):
    i=draft(client,payload); approve(client,i); login(client,'clerk')
    a=client.post('/api/registry',json={'document_id':i,'direction':'outgoing'})
    b=client.post('/api/registry',json={'document_id':i,'direction':'outgoing'})
    assert a.status_code == b.status_code == 200
    assert a.json()['number'] == b.json()['number']

def test_incoming_registry(client, payload):
    i=draft(client,payload); login(client,'clerk')
    assert client.post('/api/registry',json={'document_id':i,'direction':'incoming'}).status_code == 200

def test_cross_origin_write_rejected(client, payload):
    login(client)
    assert client.post('/api/documents',json=payload,headers={'Origin':'https://evil.example'}).status_code == 403

def test_missing_document(client):
    login(client)
    assert client.get('/api/documents/999999').status_code == 404
