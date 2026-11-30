import os
import json
from pathlib import Path
from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import JSONResponse, FileResponse, Response
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, delete, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import Base, engine, SessionLocal, get_db, lock_transaction
from .models import User, Employer, WorkEntry, Payment, PaymentAllocation, AuditEvent
from .schemas import EmployerIn, WorkIn, PaymentIn, Transcript, RequestIn, GrievanceIn, SpeechIn, Correction, Confirmed, Language, Strict
from .services import ledger as l
from .services.extraction import extract
from .services.integrations import enhanced_extract, sarvam
from .services.documents import payment_request, grievance

@asynccontextmanager
async def lifespan(app):
    with SessionLocal.begin() as db:
        lock_transaction(db)
        Base.metadata.create_all(db.connection())
        if os.getenv('DEMO_SEED', 'true').lower() == 'true': l.seed(db)
        elif not db.get(User, 1): db.add(User(id=1, name='Demo worker'))
    yield

app = FastAPI(title='ShramSaathi AI', lifespan=lifespan)
DB = Annotated[Session, Depends(get_db)]

@app.middleware('http')
async def security(request: Request, call_next):
    if request.method in ('POST','PUT','PATCH','DELETE'):
        origin = request.headers.get('origin')
        # Vercel terminates TLS before forwarding to the backend service.
        # Compare host plus an allowed web scheme; never accept arbitrary origins.
        from urllib.parse import urlsplit
        origin_url = urlsplit(origin) if origin else None
        if origin_url and (origin_url.scheme not in ('http', 'https') or origin_url.netloc != request.headers.get('host')):
            return JSONResponse({'error': {'code': 403, 'message': 'Cross-origin writes are disabled'}}, status_code=403)
        try: length = int(request.headers.get('content-length', '0'))
        except ValueError: return JSONResponse({'error': {'code': 400, 'message': 'Invalid content length'}}, status_code=400)
        if length > 8 * 1024 * 1024:
            return JSONResponse({'error': {'code': 413, 'message': 'Upload exceeds 8 MB'}}, status_code=413)
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Permissions-Policy'] = 'microphone=(self), camera=(), geolocation=()'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self' blob: data:; connect-src 'self' https://huggingface.co https://*.huggingface.co https://*.hf.co; object-src 'none'; frame-ancestors 'none'; base-uri 'self'"
    if request.url.path.startswith('/api'): response.headers['Cache-Control'] = 'no-store'
    return response

@app.exception_handler(HTTPException)
async def http_error(_, exc):
    return JSONResponse({'error': {'code': exc.status_code, 'message': str(exc.detail)}}, status_code=exc.status_code)

@app.exception_handler(RequestValidationError)
async def validation_error(_, exc):
    return JSONResponse({'error': {'code': 422, 'message': '; '.join('.'.join(map(str,e['loc'][1:])) + ': ' + e['msg'] for e in exc.errors())}}, status_code=422)

@app.exception_handler(IntegrityError)
async def integrity_error(_, exc):
    return JSONResponse({'error': {'code': 409, 'message': 'A conflicting record already exists. Refresh and retry.'}}, status_code=409)

@app.get('/api/health')
def health(db: DB):
    db.execute(text('SELECT 1'))
    return {'status': 'ok', 'application': 'ShramSaathi AI'}

@app.get('/api/capabilities')
def capabilities():
    return {'sarvam_configured': bool(os.getenv('SARVAM_API_KEY')), 'gemini_configured': bool(os.getenv('GEMINI_API_KEY')), 'extraction': 'Gemini with rules fallback' if os.getenv('GEMINI_API_KEY') else 'deterministic rules', 'speech': 'Sarvam with browser fallback' if os.getenv('SARVAM_API_KEY') else 'Browser speech, if supported', 'languages': ['hi-IN','ml-IN','bn-IN','ta-IN','en-IN'], 'single_user_demo': True, 'offline_audio': False, 'demo_reset': os.getenv('ALLOW_DEMO_RESET','true').lower() == 'true'}

@app.get('/api/dashboard')
def dashboard(db: DB): return l.ledger(db)

class ProfileIn(Strict):
    preferred_language: Language

@app.patch('/api/profile')
def profile(data: ProfileIn, db: DB):
    u = db.get(User, 1)
    u.preferred_language = data.preferred_language
    return l.snapshot(u)

@app.get('/api/employers')
def employers(db: DB): return l.ledger(db)['employers']

@app.post('/api/employers', status_code=201)
def add_employer(data: EmployerIn, db: DB):
    aliases = [a.strip() for a in data.aliases if a.strip()]
    if any(len(a)>100 for a in aliases): raise HTTPException(422,'Alias is too long')
    all_names = {n.casefold() for e in l.ledger(db)['employers'] for n in [e['name'],*e['aliases']]}
    if any(n.casefold() in all_names for n in [data.name,*aliases]): raise HTTPException(409,'Employer name or alias already exists')
    e = Employer(user_id=1, name=data.name, aliases=l.canonical(aliases), location=data.location, optional_contact=data.optional_contact)
    db.add(e); db.flush()
    l.audit(db, 'employer.created', e.id, l.snapshot(e))
    return {**l.snapshot(e), 'aliases': aliases}

@app.get('/api/work-entries')
def works(db: DB): return l.ledger(db)['work_entries']

@app.post('/api/work-entries', status_code=201)
def add_work(data: WorkIn, db: DB):
    obj, duplicate = l.create_work(db, data)
    return {'record': l.snapshot(obj), 'duplicate': duplicate}

@app.get('/api/payments')
def payments(db: DB): return l.ledger(db)['payments']

@app.post('/api/payments', status_code=201)
def add_payment(data: PaymentIn, db: DB):
    obj, duplicate = l.create_payment(db, data)
    return {'record': l.snapshot(obj), 'duplicate': duplicate}

@app.patch('/api/{kind}/{record_id}')
def correct(kind: str, record_id: int, data: Correction, db: DB):
    if kind not in ('work-entries','payments'): raise HTTPException(404,'Not found')
    obj = db.get(WorkEntry if kind == 'work-entries' else Payment, record_id)
    if not obj or obj.user_id != 1: raise HTTPException(404, 'Record not found')
    if obj.version != data.expected_version: raise HTTPException(409, 'Record changed. Refresh before correcting it.')
    before = l.snapshot(obj)
    if kind == 'payments':
        if data.amount_paise is None or any(v is not None for v in (data.hours,data.quantity,data.rate_paise)): raise HTTPException(422,'Payment corrections require only an amount')
        obj.amount_paise = data.amount_paise
    else:
        if data.amount_paise is not None: raise HTTPException(422,'Use rate, hours or quantity for work corrections')
        if all(v is None for v in (data.hours,data.quantity,data.rate_paise)): raise HTTPException(422,'Supply a correction')
        if data.quantity is not None and obj.wage_type != 'piece_rate': raise HTTPException(422,'Quantity applies only to piece-rate work')
        if data.rate_paise is not None: obj.rate_paise = data.rate_paise
        if data.hours is not None: obj.hours = str(data.hours)
        if data.quantity is not None: obj.quantity = str(data.quantity)
        obj.agreed_wage_paise = l.earnings(obj.wage_type, obj.rate_paise, obj.hours, obj.quantity)
    obj.version += 1
    db.flush()
    l.audit(db, 'work.corrected' if kind == 'work-entries' else 'payment.corrected', obj.id, {'before': before, 'after': l.snapshot(obj), 'reason': data.reason})
    l.allocate(db, obj.employer_id)
    return l.snapshot(obj)

async def extracted(data, db):
    employers = l.ledger(db)['employers']
    return await enhanced_extract(data, extract(data.text, data.recorded_at, employers), [{'id':e['id'],'name':e['name'],'aliases':e['aliases']} for e in employers])

@app.post('/api/extract')
async def extract_endpoint(data: Transcript, db: DB): return await extracted(data, db)

@app.post('/api/assistant/query')
async def assistant(data: Transcript, db: DB):
    x = await extracted(data, db)
    d = l.ledger(db)
    if x.employer and x.employer_id is None:
        return {'extraction': x, 'answer': 'I could not identify that employer. Choose or add an employer first.', 'action': 'choose_employer', 'answer_language': 'en-IN'}
    w = [w for w in d['work_entries'] if not x.employer_id or w['employer_id'] == x.employer_id]
    p = [p for p in d['payments'] if not x.employer_id or p['employer_id'] == x.employer_id]
    if x.period_start:
        w = [w for w in w if x.period_start <= w['work_date'] <= x.period_end]
        p = [p for p in p if x.period_start <= p['payment_date'] <= x.period_end]
    subject = x.employer or 'All employers'
    value = None
    if x.intent == 'query_balance':
        value = sum(r['outstanding_paise'] for r in w)
        answer = f'{subject}: INR {value/100:,.2f} outstanding for the selected work records.'
    elif x.intent == 'query_work_days':
        value = len(set(r['work_date'] for r in w))
        answer = f'You worked on {value} distinct days in the selected period.'
    elif x.intent == 'query_payment_history': answer = f'{len(p)} payments received, totalling INR {sum(r["amount_paise"] for r in p)/100:,.2f}.'
    elif x.intent in ('record_work','record_payment'): answer = 'Review and complete the confirmation card. Nothing has been saved yet.'
    elif x.intent == 'generate_payment_request': answer = 'Choose the employer and language in the Grievance Centre, then review your payment request.'
    elif x.intent == 'generate_grievance': answer = 'Choose the employer in the Grievance Centre and download your report. Nothing is submitted automatically.'
    elif x.intent == 'correct_record': answer = 'Open the ledger, choose a record and use Correct. Every confirmed correction is recorded in the audit history.'
    else: answer = 'Say: I worked eight hours today for Raju, wage 900 rupees, received 500 rupees. Or ask: How much does Raju owe me?'
    return {'extraction': x, 'answer': answer, 'answer_language':'en-IN', 'action': x.intent, 'value': value, 'payments': p if x.intent == 'query_payment_history' else [], 'work_entries': w if x.intent in ('query_balance','query_work_days') else []}

@app.post('/api/payment-request')
async def request_payment(data: RequestIn, db: DB): return await payment_request(db, data)

@app.post('/api/grievance/generate')
def generate(data: GrievanceIn, db: DB):
    try: content = grievance(db, data)
    except (OSError, ImportError): raise HTTPException(503, 'PDF renderer unavailable. Use the Docker image with its rendering libraries installed.')
    return Response(content, media_type='application/pdf', headers={'Content-Disposition': 'attachment; filename="ShramSaathi_Grievance.pdf"'})

@app.get('/api/audit/verify')
def audit_verify(db: DB): return l.verify(db)

@app.post('/api/sync')
def sync(data: dict, db: DB):
    items = data.get('items', [])
    if not isinstance(items,list) or not 1 <= len(items) <= 50: raise HTTPException(422,'Send 1 to 50 queued records')
    results = []
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get('payload'), dict):
            results.append({'client_generated_id': None, 'status': 'failed', 'error': 'Each queue item requires a payload object'})
            continue
        try:
            with db.begin_nested():
                if item.get('kind') == 'work': obj, duplicate = l.create_work(db, WorkIn.model_validate(item['payload']))
                elif item.get('kind') == 'payment': obj, duplicate = l.create_payment(db, PaymentIn.model_validate(item['payload']))
                else: raise ValueError('Unknown queue item kind')
                results.append({'client_generated_id': obj.client_generated_id, 'status': 'synchronised', 'duplicate': duplicate})
        except (ValueError, KeyError, HTTPException, IntegrityError) as exc:
            results.append({'client_generated_id': item.get('payload',{}).get('client_generated_id'), 'status': 'failed', 'error': str(exc.detail) if isinstance(exc,HTTPException) else 'Invalid or conflicting record. Review before retry.'})
    return {'results': results}

@app.post('/api/voice/transcribe')
async def transcribe(file: UploadFile = File(...), language: Language = Form('en-IN'), consent: bool = Form(False)):
    if not consent: raise HTTPException(422,'Recording consent is required')
    mime = (file.content_type or '').split(';')[0]
    if mime not in ('audio/webm','audio/ogg','audio/wav','audio/mpeg','audio/mp4','video/webm'): raise HTTPException(415,'Unsupported audio format')
    audio = await file.read(8*1024*1024+1)
    await file.close()
    if len(audio)>8*1024*1024: raise HTTPException(413,'Audio exceeds 8 MB')
    valid = (audio.startswith(b'RIFF') or audio.startswith(b'OggS') or audio.startswith(b'\x1aE\xdf\xa3') or audio.startswith(b'ID3') or audio[:1] == b'\xff' or audio[4:8] == b'ftyp')
    if not valid: raise HTTPException(415,'Invalid audio file signature')
    try:
        result = await sarvam('/speech-to-text', audio=(audio,mime), language=language)
        if not result.get('transcript'): raise ValueError('No transcript')
        return {'text': result['transcript'], 'source': 'Sarvam', 'language': result.get('language_code')}
    except Exception: raise HTTPException(503,'Sarvam transcription unavailable. Retry browser speech or type the transcript. Audio was not retained.')

@app.post('/api/voice/synthesize')
async def synthesize(data: SpeechIn):
    try:
        result = await sarvam('/text-to-speech', payload={'text': data.text,'language_code':data.language,'model':os.getenv('SARVAM_TTS_MODEL','bulbul:v3'),'speaker':'shubh','output_audio_codec':'wav'})
        return {'audios':result['audios'], 'source':'Sarvam'}
    except Exception: raise HTTPException(503,'Sarvam speech unavailable. Use a matching installed browser voice.')

@app.post('/api/demo/reset')
def reset(data: Confirmed, db: DB):
    if os.getenv('ALLOW_DEMO_RESET','true').lower() != 'true': raise HTTPException(403,'Demo reset is disabled')
    for model in [PaymentAllocation,AuditEvent,Payment,WorkEntry,Employer,User]: db.execute(delete(model))
    db.flush(); db.expire_all(); l.seed(db)
    return {'status':'reset', 'dashboard':l.ledger(db)}

FRONTEND = Path(os.getenv('FRONTEND_DIST', Path(__file__).resolve().parents[2] / 'frontend' / 'dist'))
if (FRONTEND / 'assets').exists(): app.mount('/assets', StaticFiles(directory=FRONTEND/'assets'), name='assets')

@app.get('/{path:path}')
def spa(path: str):
    if path.startswith('api/'): raise HTTPException(404,'API endpoint not found')
    target = (FRONTEND / path).resolve()
    if FRONTEND.resolve() in target.parents and target.is_file(): return FileResponse(target)
    if (FRONTEND / 'index.html').exists(): return FileResponse(FRONTEND / 'index.html')
    raise HTTPException(503,'Build the frontend with npm run build, or start with docker compose up --build.')
