"""
Book API Endpoints
==================
Prefix: ``/api/v1/books``

| Method | Path        | Description              |
|--------|-------------|--------------------------|
| POST   | /           | Add a new book           |
| GET    | /           | List books (filterable)  |
| GET    | /{book_id}  | Get one book by ID       |
| PATCH  | /{book_id}  | Update a book            |
| DELETE | /{book_id}  | Delete a book            |
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.crud import book as book_crud

router = APIRouter(prefix="/api/v1/books", tags=["Books"])


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    """Add a new book to the library."""
    return book_crud.create_book(db, payload)


@router.get("/", response_model=list[BookResponse])
def list_books(
    skip: int = 0,
    limit: int = 100,
    available_only: bool = Query(False, description="If true, return only available books"),
    db: Session = Depends(get_db),
):
    """Return a paginated list of books."""
    return book_crud.get_books(db, skip=skip, limit=limit, available_only=available_only)


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Get a single book by ID."""
    book = book_crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.patch("/{book_id}", response_model=BookResponse)
def update_book(book_id: int, payload: BookUpdate, db: Session = Depends(get_db)):
    """Update an existing book (partial update)."""
    book = book_crud.update_book(db, book_id, payload)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Delete a book by ID."""
    deleted = book_crud.delete_book(db, book_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")
