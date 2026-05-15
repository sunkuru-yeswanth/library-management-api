"""
Book CRUD Operations
====================
Database helpers for the ``books`` table.
"""

from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate


def create_book(db: Session, payload: BookCreate) -> Book:
    """Insert a new book and return it with its author pre-loaded."""
    book = Book(**payload.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    # Eagerly load the author relationship for the response
    db.refresh(book, attribute_names=["author"])
    return book


def get_book(db: Session, book_id: int) -> Optional[Book]:
    """Return a single book (with author) by primary key, or None."""
    return (
        db.query(Book)
        .options(joinedload(Book.author))
        .filter(Book.id == book_id)
        .first()
    )


def get_books(
    db: Session, skip: int = 0, limit: int = 100, available_only: bool = False
) -> list[Book]:
    """Return a paginated list of books, optionally filtered by availability."""
    query = db.query(Book).options(joinedload(Book.author))
    if available_only:
        query = query.filter(Book.available.is_(True))
    return query.offset(skip).limit(limit).all()


def update_book(db: Session, book_id: int, payload: BookUpdate) -> Optional[Book]:
    """Update an existing book. Returns updated row or None."""
    book = get_book(db, book_id)
    if not book:
        return None

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(book, field, value)

    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book_id: int) -> bool:
    """Delete a book by ID. Returns True if deleted, False if not found."""
    book = get_book(db, book_id)
    if not book:
        return False

    db.delete(book)
    db.commit()
    return True
