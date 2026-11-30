"""Exercise the newly provisioned fictional demo DB; never print credentials."""
import os
import sys
from pathlib import Path
from io import BytesIO
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import dotenv_values
config = dotenv_values('tmp/vercel-production.env')
assert config.get('DATABASE_URL'), 'Expected linked Neon database configuration'
os.environ['DATABASE_URL'] = config['DATABASE_URL']
os.environ['PDF_RENDERER'] = 'fpdf'
from fastapi.testclient import TestClient
from backend.app.main import app
from pypdf import PdfReader

with TestClient(app) as client:
    assert client.post('/api/demo/reset', json={'confirmed': True}).status_code == 200
    initial = client.get('/api/dashboard').json()
    assert initial['totals']['outstanding_paise'] == 80000
    eid = initial['employers'][0]['id']
    payload = {'confirmed': True, 'client_generated_id': str(uuid4()), 'employer_id': eid, 'work_date': datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat(), 'hours': 8, 'wage_type': 'daily', 'rate_paise': 90000, 'payment_received_paise': 50000, 'device_recorded_at': datetime.now(ZoneInfo('Asia/Kolkata')).isoformat()}
    saved = client.post('/api/work-entries', json=payload)
    assert saved.status_code == 201, saved.text
    assert client.post('/api/work-entries', json=payload).json()['duplicate']
    totals = client.get('/api/dashboard').json()['totals']
    assert [totals[k] for k in ['earned_paise','received_paise','outstanding_paise']] == [270000,150000,120000]
    assert client.get('/api/audit/verify').json()['valid']
    request = client.post('/api/payment-request', json={'employer_id':eid, 'language':'ml-IN'}).json()
    assert request['outstanding_paise'] == 120000 and '1,200.00' in request['text']
    response = client.post('/api/grievance/generate', json={'employer_id':eid, 'witness':'राजू · রাজু · രാജു · ராஜு'})
    assert response.status_code == 200 and response.content.startswith(b'%PDF')
    Path('tmp/qa/hosted-grievance.pdf').write_bytes(response.content)
    text = ' '.join(p.extract_text() for p in PdfReader(BytesIO(response.content)).pages)
    assert '1,200.00' in text and '2,700.00' in text
with TestClient(app) as reopened:
    assert reopened.get('/api/dashboard').json()['totals']['outstanding_paise'] == 120000
    reopened.post('/api/demo/reset', json={'confirmed': True}).raise_for_status()
print('PASS: real Neon seed, atomic work/payment, idempotency, totals, audit, Malayalam request, Unicode PDF and reopened application persistence; demo reset to initial state.')
