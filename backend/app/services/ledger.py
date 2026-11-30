import hashlib
import json
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from sqlalchemy import select, delete
from ..models import User, Employer, WorkEntry, Payment, PaymentAllocation, AuditEvent, now
from ..schemas import WorkIn, PaymentIn

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), default=str)

def digest(value):
    return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()

def snapshot(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}

def audit(db, kind, record_id, data):
    last = db.scalar(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(1))
    stamp = now()
    previous = last.current_hash if last else '0' * 64
    payload = {'event_type': kind, 'record_id': record_id, 'data': data, 'timestamp': stamp, 'previous_hash': previous, 'user_id': 1}
    db.add(AuditEvent(user_id=1, event_type=kind, record_id=record_id, canonical_data=canonical(data), previous_hash=previous, current_hash=digest(payload), timestamp=stamp))
    db.flush()

def verify(db):
    previous = '0' * 64
    events = db.scalars(select(AuditEvent).order_by(AuditEvent.id)).all()
    latest = {}
    for e in events:
        try:
            data = json.loads(e.canonical_data)
            payload = {'event_type': e.event_type, 'record_id': e.record_id, 'data': data, 'timestamp': e.timestamp, 'previous_hash': e.previous_hash, 'user_id': e.user_id}
            if e.previous_hash != previous or digest(payload) != e.current_hash:
                return {'valid': False, 'events': len(events), 'failed_event': e.id, 'reason': 'Hash chain mismatch'}
            if e.event_type.startswith(('work.', 'payment.')):
                latest[(e.event_type.split('.')[0], e.record_id)] = data.get('after', data)
            previous = e.current_hash
        except (ValueError, TypeError):
            return {'valid': False, 'events': len(events), 'failed_event': e.id, 'reason': 'Invalid event data'}
    for (kind, rid), data in latest.items():
        obj = db.get(WorkEntry if kind == 'work' else Payment, rid)
        if obj is None or snapshot(obj) != data:
            return {'valid': False, 'events': len(events), 'reason': 'Current record differs from audit snapshot'}
    for model, kind in [(WorkEntry, 'work'), (Payment, 'payment')]:
        if any((kind, r.id) not in latest for r in db.scalars(select(model)).all()):
            return {'valid': False, 'events': len(events), 'reason': 'Unaudited record'}
    return {'valid': True, 'events': len(events), 'head': previous, 'limitation': 'A privileged attacker can rewrite the entire database and recompute this chain. No external anchoring.'}

def employer(db, eid):
    obj = db.get(Employer, eid)
    if obj is None or obj.user_id != 1:
        raise HTTPException(404, 'Employer not found')
    return obj

def earnings(wage_type, rate, hours=None, quantity=1):
    multiplier = Decimal(str(hours)) if wage_type == 'hourly' else Decimal(str(quantity)) if wage_type == 'piece_rate' else Decimal(1)
    return int((Decimal(rate) * multiplier).quantize(Decimal('1'), rounding=ROUND_HALF_UP))

def allocate(db, eid):
    """Rebuild derived allocations after writes. Explicit references reserve their work first.
    Period-bound payments never spill outside their confirmed period. Excess stays credit.
    """
    works = db.scalars(select(WorkEntry).where(WorkEntry.employer_id == eid, WorkEntry.user_id == 1).order_by(WorkEntry.work_date, WorkEntry.id)).all()
    payments = db.scalars(select(Payment).where(Payment.employer_id == eid, Payment.user_id == 1).order_by(Payment.payment_date, Payment.id)).all()
    if payments:
        db.execute(delete(PaymentAllocation).where(PaymentAllocation.payment_id.in_([p.id for p in payments])))
    remaining = {w.id: w.agreed_wage_paise for w in works}
    for p in sorted(payments, key=lambda p: p.optional_work_entry_id is None):
        credit = p.amount_paise
        for w in works:
            if p.optional_work_entry_id and w.id != p.optional_work_entry_id:
                continue
            if p.period_start and not p.period_start <= w.work_date <= p.period_end:
                continue
            used = min(credit, remaining[w.id])
            if used:
                db.add(PaymentAllocation(payment_id=p.id, work_entry_id=w.id, allocated_amount_paise=used))
                remaining[w.id] -= used
                credit -= used
    db.flush()

def check_duplicate(db, model, client_id, payload):
    old = db.scalar(select(model).where(model.client_generated_id == client_id))
    if old and old.request_hash != digest(payload):
        raise HTTPException(409, 'This client ID was already used for different data. Refresh before retrying.')
    return old

def create_work(db, data: WorkIn):
    payload = data.model_dump(mode='json')
    old = check_duplicate(db, WorkEntry, data.client_generated_id, payload)
    if old:
        return old, True
    employer(db, data.employer_id)
    wage = earnings(data.wage_type, data.rate_paise, data.hours, data.quantity)
    w = WorkEntry(user_id=1, client_generated_id=data.client_generated_id, request_hash=digest(payload), employer_id=data.employer_id, work_date=data.work_date.isoformat(), location=data.location, hours=str(data.hours) if data.hours else None, wage_type=data.wage_type, rate_paise=data.rate_paise, quantity=str(data.quantity), agreed_wage_paise=wage, notes=data.notes, device_recorded_at=data.device_recorded_at.isoformat())
    db.add(w)
    db.flush()
    audit(db, 'work.created', w.id, snapshot(w))
    if data.payment_received_paise:
        create_payment(db, PaymentIn(confirmed=True, client_generated_id=f'workpay:{w.id}:{data.client_generated_id}'[:100], employer_id=w.employer_id, amount_paise=data.payment_received_paise, payment_date=data.work_date, optional_work_entry_id=w.id))
    allocate(db, w.employer_id)
    return w, False

def create_payment(db, data: PaymentIn):
    payload = data.model_dump(mode='json')
    old = check_duplicate(db, Payment, data.client_generated_id, payload)
    if old:
        return old, True
    employer(db, data.employer_id)
    if data.optional_work_entry_id:
        w = db.get(WorkEntry, data.optional_work_entry_id)
        if not w or w.employer_id != data.employer_id or w.user_id != 1:
            raise HTTPException(422, 'Payment and work must belong to the same worker and employer')
        if data.period_start and not data.period_start.isoformat() <= w.work_date <= data.period_end.isoformat():
            raise HTTPException(422, 'Referenced work lies outside the selected period')
    p = Payment(user_id=1, request_hash=digest(payload), **{k: v for k, v in payload.items() if k != 'confirmed'})
    db.add(p)
    db.flush()
    audit(db, 'payment.created', p.id, snapshot(p))
    allocate(db, p.employer_id)
    return p, False

def ledger(db):
    allocations = db.scalars(select(PaymentAllocation)).all()
    works, payments, employers = [], [], []
    for w in db.scalars(select(WorkEntry).where(WorkEntry.user_id == 1).order_by(WorkEntry.work_date.desc(), WorkEntry.id.desc())):
        paid = sum(a.allocated_amount_paise for a in allocations if a.work_entry_id == w.id)
        works.append({**snapshot(w), 'allocated_paise': paid, 'outstanding_paise': w.agreed_wage_paise - paid, 'employer_name': db.get(Employer, w.employer_id).name})
    for p in db.scalars(select(Payment).where(Payment.user_id == 1).order_by(Payment.payment_date.desc(), Payment.id.desc())):
        used = sum(a.allocated_amount_paise for a in allocations if a.payment_id == p.id)
        payments.append({**snapshot(p), 'credit_paise': p.amount_paise - used, 'employer_name': db.get(Employer, p.employer_id).name})
    for e in db.scalars(select(Employer).where(Employer.user_id == 1)):
        ew, ep = [w for w in works if w['employer_id'] == e.id], [p for p in payments if p['employer_id'] == e.id]
        employers.append({**snapshot(e), 'aliases': json.loads(e.aliases), 'earned_paise': sum(w['agreed_wage_paise'] for w in ew), 'received_paise': sum(p['amount_paise'] for p in ep), 'outstanding_paise': sum(w['outstanding_paise'] for w in ew), 'credit_paise': sum(p['credit_paise'] for p in ep)})
    return {'worker': snapshot(db.get(User, 1)), 'employers': employers, 'work_entries': works, 'payments': payments, 'totals': {'earned_paise': sum(w['agreed_wage_paise'] for w in works), 'received_paise': sum(p['amount_paise'] for p in payments), 'outstanding_paise': sum(w['outstanding_paise'] for w in works), 'credit_paise': sum(p['credit_paise'] for p in payments), 'days_worked': len(set(w['work_date'] for w in works))}}

def seed(db):
    if db.get(User, 1):
        return
    db.add(User(id=1, name='Rahim', preferred_language='bn-IN', location='Kochi, Kerala'))
    db.flush()
    e = Employer(user_id=1, name='Raju Contractor', aliases=canonical(['Raju', 'राजू', 'রাজু', 'ராஜு', 'രാജു']), location='Kochi, Kerala')
    db.add(e)
    db.flush()
    today = datetime.now(ZoneInfo('Asia/Kolkata'))
    for offset in [2, 1]:
        day = today - timedelta(days=offset)
        create_work(db, WorkIn(confirmed=True, client_generated_id=f'demo-work-day-{offset}', employer_id=e.id, work_date=day.date(), hours=8, wage_type='daily', rate_paise=90000, payment_received_paise=50000, device_recorded_at=day, location='Kochi', notes='Fictional demonstration record'))
