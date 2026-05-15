"""
Book Model
==========
Represents a book stored in the ``books`` table.

Columns:
    id           – Primary key (auto-increment)
    title        – Book title (required)
    isbn         – International Standard Book Number (unique)
    page_count   – Number of pages (optional)
    available    – Whether the book can be borrowed right now
    author_id    – Foreign key → authors.id
    created_at   – Timestamp when the record was created

Relationships:
    author         – Many books → one author
    borrow_records – One book → many borrow records
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False, index=True)
    isbn = Column(String(13), nullable=False, unique=True, index=True)
    page_count = Column(Integer, nullable=True)
    available = Column(Boolean, default=True)
    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # ── Relationships ─────────────────────────────────────────────────────
    author = relationship("Author", back_populates="books")
    borrow_records = relationship(
        "BorrowRecord", back_populates="book", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Book(id={self.id}, title='{self.title}')>"
