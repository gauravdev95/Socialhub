"""SQLAlchemy setup.

DEV: SQLite file backend/socialhub.db (DATABASE_URL unset).
PROD: PostgreSQL -- set DATABASE_URL=postgresql+psycopg2://... and install
psycopg2-binary (see docker-compose.yml). The models are written for
PostgreSQL; SQLite is a dev convenience only.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import get_settings

DATABASE_URL = get_settings().database_url
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
