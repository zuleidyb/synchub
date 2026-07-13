"""
Database setup. Uses SQLite (a single local file) so the whole project
runs with zero external setup - no separate database server needed,
which keeps this easy to demo on any machine.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./synchub.db"

# check_same_thread=False is needed because FastAPI can use SQLite
# from multiple threads; safe here since our workload is light.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency: yields a DB session per-request, closes it after."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()