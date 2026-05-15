"""
Database Setup
==============
Creates:
  • engine          – the connection to PostgreSQL
  • SessionLocal    – a factory that gives us a new DB session
  • Base            – the declarative base all models inherit from

Usage in routes:
    from app.database import get_db
    @router.get("/items")
    def list_items(db: Session = Depends(get_db)):
        ...
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

# ── Engine ────────────────────────────────────────────────────────────────────
# `pool_pre_ping=True` ensures stale connections are recycled automatically.
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# ── Session factory ───────────────────────────────────────────────────────────
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ── Declarative Base ──────────────────────────────────────────────────────────
Base = declarative_base()


# ── Dependency ────────────────────────────────────────────────────────────────
def get_db():
    """
    FastAPI dependency that provides a database session per request.
    The session is automatically closed when the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
