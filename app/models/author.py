"""
Author Model
=============
Represents a book author stored in the ``authors`` table.

Columns:
    id         – Primary key (auto-increment)
    name       – Full name (required, unique)
    bio        – Short biography (optional)
    created_at – Timestamp when the record was created

Relationships:
    books – One author → many books
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship

from app.database import Base


class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    bio = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # ── Relationships ─────────────────────────────────────────────────────
    books = relationship("Book", back_populates="author", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Author(id={self.id}, name='{self.name}')>"
