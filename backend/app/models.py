from datetime import datetime, timezone
from sqlalchemy import Integer, String, Text, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

def now():
    return datetime.now(timezone.utc).isoformat()

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    preferred_language: Mapped[str] = mapped_column(default='bn-IN')
    location: Mapped[str] = mapped_column(default='Kochi, Kerala')
    created_at: Mapped[str] = mapped_column(default=now)

class Employer(Base):
    __tablename__ = 'employers'
    __table_args__ = (UniqueConstraint('user_id', 'name'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    name: Mapped[str] = mapped_column(String(100))
    aliases: Mapped[str] = mapped_column(Text, default='[]')
    location: Mapped[str] = mapped_column(default='')
    optional_contact: Mapped[str] = mapped_column(default='')
    created_at: Mapped[str] = mapped_column(default=now)

class WorkEntry(Base):
    __tablename__ = 'work_entries'
    __table_args__ = (CheckConstraint('rate_paise >= 0 AND agreed_wage_paise >= 0'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    client_generated_id: Mapped[str] = mapped_column(String(100), unique=True)
    request_hash: Mapped[str] = mapped_column(String(64))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    employer_id: Mapped[int] = mapped_column(ForeignKey('employers.id'), index=True)
    work_date: Mapped[str] = mapped_column(String(10), index=True)
    location: Mapped[str] = mapped_column(default='')
    hours: Mapped[str | None] = mapped_column(String(20), nullable=True)
    wage_type: Mapped[str] = mapped_column(String(20))
    rate_paise: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[str] = mapped_column(String(20), default='1')
    agreed_wage_paise: Mapped[int] = mapped_column(Integer)
    notes: Mapped[str] = mapped_column(Text, default='')
    device_recorded_at: Mapped[str] = mapped_column()
    server_received_at: Mapped[str] = mapped_column(default=now)
    created_at: Mapped[str] = mapped_column(default=now)
    version: Mapped[int] = mapped_column(default=1)

class Payment(Base):
    __tablename__ = 'payments'
    __table_args__ = (CheckConstraint('amount_paise >= 0'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    client_generated_id: Mapped[str] = mapped_column(String(100), unique=True)
    request_hash: Mapped[str] = mapped_column(String(64))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    employer_id: Mapped[int] = mapped_column(ForeignKey('employers.id'), index=True)
    amount_paise: Mapped[int] = mapped_column(Integer)
    payment_date: Mapped[str] = mapped_column(String(10), index=True)
    payment_type: Mapped[str] = mapped_column(default='partial')
    optional_work_entry_id: Mapped[int | None] = mapped_column(ForeignKey('work_entries.id'), nullable=True)
    period_start: Mapped[str | None] = mapped_column(nullable=True)
    period_end: Mapped[str | None] = mapped_column(nullable=True)
    created_at: Mapped[str] = mapped_column(default=now)
    version: Mapped[int] = mapped_column(default=1)

class PaymentAllocation(Base):
    __tablename__ = 'payment_allocations'
    __table_args__ = (UniqueConstraint('payment_id', 'work_entry_id'), CheckConstraint('allocated_amount_paise > 0'))
    id: Mapped[int] = mapped_column(primary_key=True)
    payment_id: Mapped[int] = mapped_column(ForeignKey('payments.id'), index=True)
    work_entry_id: Mapped[int] = mapped_column(ForeignKey('work_entries.id'), index=True)
    allocated_amount_paise: Mapped[int] = mapped_column(Integer)

class AuditEvent(Base):
    __tablename__ = 'audit_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    event_type: Mapped[str] = mapped_column(String(50))
    record_id: Mapped[int] = mapped_column()
    canonical_data: Mapped[str] = mapped_column(Text)
    previous_hash: Mapped[str] = mapped_column(String(64))
    current_hash: Mapped[str] = mapped_column(String(64), unique=True)
    timestamp: Mapped[str] = mapped_column(default=now)
