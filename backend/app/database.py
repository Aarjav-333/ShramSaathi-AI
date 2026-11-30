import os
from pathlib import Path
from sqlalchemy import create_engine, event, text
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./data/shramsaathi.db')
if os.getenv('VERCEL') and DATABASE_URL.startswith('sqlite:'):
    raise RuntimeError('Vercel requires a persistent hosted DATABASE_URL; temporary SQLite is disabled')
if DATABASE_URL.startswith(('postgres://', 'postgresql://')):
    DATABASE_URL = 'postgresql+psycopg://' + DATABASE_URL.split('://', 1)[1]
IS_SQLITE = DATABASE_URL.startswith('sqlite:')
if DATABASE_URL.startswith('sqlite:///') and ':memory:' not in DATABASE_URL:
    Path(DATABASE_URL.removeprefix('sqlite:///')).parent.mkdir(parents=True, exist_ok=True)
engine = create_engine(DATABASE_URL, **(
    {'connect_args': {'check_same_thread': False, 'timeout': 30}} if IS_SQLITE else
    {'poolclass': NullPool, 'connect_args': {'connect_timeout': 15}}
))

@event.listens_for(engine, 'connect')
def sqlite_settings(connection, _):
    if IS_SQLITE:
        connection.execute('PRAGMA foreign_keys=ON')
        connection.execute('PRAGMA journal_mode=WAL')

class Base(DeclarativeBase):
    pass

SessionLocal = sessionmaker(engine, expire_on_commit=False)

def lock_transaction(db):
    # One demo worker: transaction-scoped PostgreSQL lock preserves the same
    # serialization guarantees as SQLite, including pooled Neon connections.
    db.execute(text('BEGIN IMMEDIATE' if IS_SQLITE else 'SELECT pg_advisory_xact_lock(738239104)'))

def get_db():
    with SessionLocal() as db:
        # Serialize mutations, allocations and hash-chain appends across processes.
        lock_transaction(db)
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
