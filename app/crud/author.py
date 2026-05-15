"""
Author CRUD Operations
======================
Pure database helpers – no HTTP logic here.
Each function receives a SQLAlchemy ``Session`` and returns model instances.
"""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.author import Author
from app.schemas.author import AuthorCreate, AuthorUpdate


def create_author(db: Session, payload: AuthorCreate) -> Author:
    """Insert a new author and return the created row."""
    author = Author(**payload.model_dump())
    db.add(author)
    db.commit()
    db.refresh(author)
    return author


def get_author(db: Session, author_id: int) -> Optional[Author]:
    """Return a single author by primary key, or None."""
    return db.query(Author).filter(Author.id == author_id).first()


def get_authors(db: Session, skip: int = 0, limit: int = 100) -> list[Author]:
    """Return a paginated list of authors."""
    return db.query(Author).offset(skip).limit(limit).all()


def update_author(db: Session, author_id: int, payload: AuthorUpdate) -> Optional[Author]:
    """Update an existing author. Returns the updated row, or None if not found."""
    author = get_author(db, author_id)
    if not author:
        return None

    # Only update fields that were explicitly provided
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(author, field, value)

    db.commit()
    db.refresh(author)
    return author


def delete_author(db: Session, author_id: int) -> bool:
    """Delete an author by ID. Returns True if deleted, False if not found."""
    author = get_author(db, author_id)
    if not author:
        return False

    db.delete(author)
    db.commit()
    return True
