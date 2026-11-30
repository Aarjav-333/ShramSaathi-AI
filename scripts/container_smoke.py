"""Exercise the actual HTTP deployment. Uses only fictional demo data."""
import json
import urllib.request
from pathlib import Path
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo
import sys
import os

BASE=os.getenv('APP_URL','http://localhost:3000')
def call(path,data=None):
    req=urllib.request.Request(BASE+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'} if data is not None else {})
    with urllib.request.urlopen(req,timeout=30) as r:
        content=r.read()
        return json.loads(content) if 'application/json' in r.headers.get('Content-Type','') else content

if __name__=='__main__':
    if '--verify-persistence' in sys.argv:
        totals=call('/api/dashboard')['totals']
        assert totals['earned_paise']==270000 and totals['outstanding_paise']==120000,totals
        print('PASS: third-day records persist after container restart/recreation')
        sys.exit()
    call('/api/demo/reset',{'confirmed':True})
    employer_id=call('/api/employers')[0]['id']
    assert b'<div id="root">' in call('/')
    assert b'<div id="root">' in call('/ledger')
    assert call('/api/health')['status']=='ok'
    assert call('/api/capabilities')['sarvam_configured'] is False
    stamp=datetime.now(ZoneInfo('Asia/Kolkata'))
    data={'confirmed':True,'client_generated_id':str(uuid4()),'employer_id':employer_id,'work_date':stamp.date().isoformat(),'hours':8,'wage_type':'daily','rate_paise':90000,'payment_received_paise':50000,'device_recorded_at':stamp.isoformat()}
    call('/api/work-entries',data)
    assert call('/api/work-entries',data)['duplicate']
    totals=call('/api/dashboard')['totals']
    assert (totals['earned_paise'],totals['received_paise'],totals['outstanding_paise'])==(270000,150000,120000),totals
    assert call('/api/audit/verify')['valid']
    request=call('/api/payment-request',{'employer_id':employer_id,'language':'ml-IN'})
    assert '1,200.00' in request['text']
    pdf=call('/api/grievance/generate',{'employer_id':employer_id,'witness':'Fictional demonstration witness'})
    assert pdf.startswith(b'%PDF')
    Path('tmp/qa').mkdir(parents=True,exist_ok=True)
    Path('tmp/qa/container-grievance.pdf').write_bytes(pdf)
    from pypdf import PdfReader
    content=' '.join(p.extract_text() for p in PdfReader('tmp/qa/container-grievance.pdf').pages)
    for s in ['Rahim','Raju Contractor','2,700.00','1,500.00','1,200.00','Fictional demonstration witness']:
        assert s in content,s
    print('PASS:',BASE,'frontend, SPA route, health, no-key capability, third-day totals, duplicate retry, audit, Malayalam request and PDF matching ledger')
