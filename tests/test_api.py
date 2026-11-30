import uuid
from io import BytesIO
from datetime import datetime
from backend.app.database import SessionLocal
from backend.app.models import AuditEvent,WorkEntry

def work(**kw):
    return {'confirmed':True,'client_generated_id':str(uuid.uuid4()),'employer_id':1,'work_date':'2026-11-30','hours':8,'wage_type':'daily','rate_paise':90000,'payment_received_paise':50000,'device_recorded_at':'2026-11-30T10:00:00+05:30',**kw}
def pay(**kw):
    return {'confirmed':True,'client_generated_id':str(uuid.uuid4()),'employer_id':1,'amount_paise':50000,'payment_date':'2026-11-30',**kw}

def test_end_to_end_demo(client):
    assert client.get('/api/health').json()['status']=='ok'
    assert client.get('/api/capabilities').json()['sarvam_configured'] is False
    assert client.get('/api/dashboard').json()['totals']['outstanding_paise']==80000
    x=client.post('/api/extract',json={'text':'I worked eight hours today for Raju contractor. My agreed wage was 900 rupees, but I received only 500 rupees.','recorded_at':'2026-11-30T10:00:00+05:30'}).json()
    assert x['employer_id']==1 and x['rate']==900 and x['payment_received']==500
    assert client.post('/api/work-entries',json=work(confirmed=False)).status_code==422
    assert client.post('/api/work-entries',json=work()).status_code==201
    totals=client.get('/api/dashboard').json()['totals']
    assert (totals['earned_paise'],totals['received_paise'],totals['outstanding_paise'])==(270000,150000,120000)
    answer=client.post('/api/assistant/query',json={'text':'How much does Raju owe me?','recorded_at':'2026-11-30T10:00:00+05:30'}).json()
    assert answer['value']==120000
    request=client.post('/api/payment-request',json={'employer_id':1,'language':'ml-IN'}).json()
    assert '1,200.00' in request['text'] and 'ബാക്കിയുണ്ട്' in request['text'] and request['source'].startswith('Predefined')
    assert client.post('/api/payments',json=pay(amount_paise=20000)).status_code==201
    assert client.get('/api/dashboard').json()['totals']['outstanding_paise']==100000
    assert client.get('/api/audit/verify').json()['valid']

def test_duplicate_and_conflict(client):
    w=work();p=pay()
    assert client.post('/api/work-entries',json=w).status_code==201
    assert client.post('/api/work-entries',json=w).json()['duplicate']
    assert client.post('/api/work-entries',json={**w,'rate_paise':80000}).status_code==409
    assert client.post('/api/payments',json=p).status_code==201
    assert client.post('/api/payments',json=p).json()['duplicate']
    assert len(client.get('/api/payments').json())==4

def test_wage_types_validation(client):
    for field in ['rate_paise','payment_received_paise']:
        assert client.post('/api/work-entries',json=work(**{field:-1})).status_code==422
    assert client.post('/api/payments',json=pay(amount_paise=-1)).status_code==422
    assert client.post('/api/work-entries',json=work(wage_type='hourly',hours=None)).status_code==422
    assert client.post('/api/work-entries',json=work(wage_type='hourly',hours=8,rate_paise=10000,payment_received_paise=0)).json()['record']['agreed_wage_paise']==80000
    assert client.post('/api/work-entries',json=work(wage_type='piece_rate',quantity=20,rate_paise=5000,payment_received_paise=0)).json()['record']['agreed_wage_paise']==100000

def test_credit_fifo_isolation(client):
    other=client.post('/api/employers',json={'name':'Meera'}).json()['id']
    client.post('/api/work-entries',json=work(employer_id=other,payment_received_paise=0))
    client.post('/api/payments',json=pay(amount_paise=100000))
    d=client.get('/api/dashboard').json()
    raju=next(e for e in d['employers'] if e['id']==1)
    assert raju['outstanding_paise']==0 and raju['credit_paise']==20000
    assert next(e for e in d['employers'] if e['id']==other)['outstanding_paise']==90000
    assert client.post('/api/payments',json=pay(employer_id=other,optional_work_entry_id=1)).status_code==422
    w=client.post('/api/work-entries',json=work(payment_received_paise=0)).json()['record']
    assert next(wi for wi in client.get('/api/work-entries').json() if wi['id']==w['id'])['allocated_paise']==20000

def test_fifo_and_period_scope(client):
    client.post('/api/payments',json=pay(amount_paise=30000))
    w=sorted(client.get('/api/work-entries').json(),key=lambda w:w['work_date'])
    assert w[0]['outstanding_paise']==10000 and w[1]['outstanding_paise']==40000
    client.post('/api/payments',json=pay(amount_paise=100000,period_start='2000-01-01',period_end='2000-01-07'))
    assert client.get('/api/dashboard').json()['totals']['outstanding_paise']==50000
    assert client.get('/api/dashboard').json()['totals']['credit_paise']==100000

def test_corrections_and_tampering(client):
    r=client.patch('/api/work-entries/1',json={'confirmed':True,'expected_version':1,'reason':'Correct agreed wage','rate_paise':100000})
    assert r.status_code==200
    assert client.get('/api/dashboard').json()['totals']['outstanding_paise']==90000
    assert client.get('/api/audit/verify').json()['valid']
    assert client.patch('/api/work-entries/1',json={'confirmed':True,'expected_version':1,'reason':'stale version','rate_paise':0}).status_code==409
    with SessionLocal.begin() as db: db.get(AuditEvent,1).canonical_data='{}'
    assert not client.get('/api/audit/verify').json()['valid']

def test_material_tampering(client):
    with SessionLocal.begin() as db: db.get(WorkEntry,1).rate_paise=1
    assert not client.get('/api/audit/verify').json()['valid']

def test_sync_retry_and_partial_failure(client):
    item={'kind':'work','payload':work()}
    invalid={'kind':'payment','payload':pay(amount_paise=-3)}
    r=client.post('/api/sync',json={'items':[item,invalid]}).json()['results']
    assert [i['status'] for i in r]==['synchronised','failed']
    r=client.post('/api/sync',json={'items':[item]}).json()['results']
    assert r[0]['duplicate']
    assert len(client.get('/api/work-entries').json())==3

def test_security_and_errors(client):
    assert client.post('/api/payments',json=pay(),headers={'origin':'https://attacker.example'}).status_code==403
    assert client.get('/api/does-not-exist').status_code==404
    assert client.post('/api/voice/synthesize',json={'text':'hello'}).status_code==503
    assert client.post('/api/voice/transcribe',files={'file':('bad.webm',b'not audio','audio/webm')},data={'consent':'true'}).status_code==415
    assert client.post('/api/voice/transcribe',files={'file':('bad.txt',b'text','text/plain')},data={'consent':'true'}).status_code==415
    assert client.get('/api/health').headers['x-content-type-options']=='nosniff'
    assert client.post('/api/sync',json={'items':[3]}).json()['results'][0]['status']=='failed'

def test_pdf(client):
    r=client.post('/api/grievance/generate',json={'employer_id':1,'witness':'Fictional witness'} )
    if r.status_code==503:
        import pytest
        pytest.skip('Local native PDF libraries unavailable; container verification required')
    assert r.status_code==200 and r.content.startswith(b'%PDF')
    from pypdf import PdfReader
    text=' '.join(p.extract_text() for p in PdfReader(BytesIO(r.content)).pages)
    for expected in ['Rahim','Raju Contractor','800.00','1,800.00','1,000.00','Fictional witness','1800 42555 214']:
        assert expected in text

def test_serverless_pdf(client, monkeypatch):
    monkeypatch.setenv('PDF_RENDERER', 'fpdf')
    response = client.post('/api/grievance/generate', json={'employer_id': 1, 'witness': 'राजू · রাজু · രാജു · ராஜு'})
    assert response.status_code == 200 and response.content.startswith(b'%PDF')
    from pypdf import PdfReader
    reader = PdfReader(BytesIO(response.content))
    content = ' '.join(page.extract_text() for page in reader.pages)
    for value in ['Rahim', 'Raju Contractor', '800.00', '1,800.00', '1,000.00', 'PASS', '1800 42555 214']:
        assert value in content
    assert len(reader.pages) >= 2
