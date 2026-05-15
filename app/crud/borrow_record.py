"""
Borrow Record CRUD Operations
==============================
Handles the business logic of borrowing and returning books.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.borrow_record import BorrowRecord
from app.schemas.borrow_record import BorrowRecordCreate


def borrow_book(db: Session, payload: BorrowRecordCreate) -> BorrowRecord:
    """
    Create a borrow record and mark the book as unavailable.

    Raises:
        ValueError: If the book does not exist or is already borrowed.
    """
    book = db.query(Book).filter(Book.id == payload.book_id).first()
    if not book:
        raise ValueError(f"Book with id {payload.book_id} not found.")
    if not book.available:
        raise ValueError(f"Book '{book.title}' is currently not available.")

    # Mark book as borrowed
    book.available = False

    record = BorrowRecord(
        book_id=payload.book_id,
        borrower_name=payload.borrower_name,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def return_book(db: Session, record_id: int) -> Optional[BorrowRecord]:
    """
    Set the return date on a borrow record and mark the book as available.

    Returns None if the record is not found.
    Raises ValueError if the book was already returned.
    """
    record = db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
    if not record:
        return None
    if record.return_date is not None:
        raise ValueError("This book has already been returned.")

    record.return_date = datetime.now(timezone.utc)

    # Mark book as available again
    book = db.query(Book).filter(Book.id == record.book_id).first()
    if book:
        book.available = True

    db.commit()
    db.refresh(record)
    return record


def get_borrow_records(db: Session, skip: int = 0, limit: int = 100) -> list[BorrowRecord]:
    """Return a paginated list of borrow records (newest first)."""
    return (
        db.query(BorrowRecord)
        .order_by(BorrowRecord.borrow_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_borrow_record(db: Session, record_id: int) -> Optional[BorrowRecord]:
    """Return a single borrow record by ID, or None."""
    return db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
