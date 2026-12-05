from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import DATABASE_URL

# pool_pre_ping checks stale connections before using them.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    """All SQLAlchemy models inherit from this base class."""
    pass

def get_db():
    """Create one database session per request and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
