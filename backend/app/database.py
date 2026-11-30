import os
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./data/shramsaathi.db')
if DATABASE_URL.startswith('sqlite:///') and ':memory:' not in DATABASE_URL:
    Path(DATABASE_URL.removeprefix('sqlite:///')).parent.mkdir(parents=True, exist_ok=True)
engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False, 'timeout': 30})

@event.listens_for(engine, 'connect')
def sqlite_settings(connection, _):
    connection.execute('PRAGMA foreign_keys=ON')
    connection.execute('PRAGMA journal_mode=WAL')

class Base(DeclarativeBase):
    pass

SessionLocal = sessionmaker(engine, expire_on_commit=False)

def get_db():
    from sqlalchemy import text
    with SessionLocal() as db:
        # Serialize mutations, allocations and hash-chain appends across processes.
        db.execute(text('BEGIN IMMEDIATE'))
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
