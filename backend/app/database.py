from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import settings


# Membuat koneksi ke PostgreSQL Supabase
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True
)


# Membuat session database
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Base untuk model database
class Base(DeclarativeBase):
    pass


# Dependency untuk endpoint FastAPI
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()