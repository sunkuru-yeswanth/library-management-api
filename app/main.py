"""
Library Management API – Application Entry Point
=================================================
Run with:
    uvicorn app.main:app --reload

Swagger UI :  http://localhost:8000/docs
ReDoc       :  http://localhost:8000/redoc
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.database import engine, Base
from app.routes import all_routers


# ── Lifespan: create tables on startup ────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create all database tables on startup (dev convenience).
    In production, use Alembic migrations instead."""
    Base.metadata.create_all(bind=engine)
    yield


# ── FastAPI application ──────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A simple **Library Management** REST API built with FastAPI and SQLAlchemy.\n\n"
        "### Features\n"
        "- Manage **Authors** (CRUD)\n"
        "- Manage **Books** (CRUD)\n"
        "- **Borrow** and **Return** books with tracking\n"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ── Register routers ─────────────────────────────────────────────────────────
for router in all_routers:
    app.include_router(router)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health_check():
    """Simple health-check endpoint."""
    return {"status": "healthy", "app": settings.APP_NAME}
