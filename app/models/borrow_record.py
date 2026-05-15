"""
Borrow Record Model
====================
Tracks when a book is borrowed and returned.

Columns:
    id            – Primary key (auto-increment)
    book_id       – Foreign key → books.id
    borrower_name – Name of the person borrowing the book
    borrow_date   – When the book was borrowed (defaults to now)
    return_date   – When the book was returned (NULL while still borrowed)

Relationships:
    book – Many borrow records → one book
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class BorrowRecord(Base):
    __tablename__ = "borrow_records"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    borrower_name = Column(String(255), nullable=False)
    borrow_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    return_date = Column(DateTime, nullable=True)

    # ── Relationships ─────────────────────────────────────────────────────
    book = relationship("Book", back_populates="borrow_records")

    def __repr__(self) -> str:
        return (
            f"<BorrowRecord(id={self.id}, book_id={self.book_id}, "
            f"borrower='{self.borrower_name}')>"
        )
