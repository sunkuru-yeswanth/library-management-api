"""
Author API Endpoints
====================
Prefix: ``/api/v1/authors``

| Method | Path          | Description                |
|--------|---------------|----------------------------|
| POST   | /             | Create a new author        |
| GET    | /             | List all authors           |
| GET    | /{author_id}  | Get one author by ID       |
| PATCH  | /{author_id}  | Update an existing author  |
| DELETE | /{author_id}  | Delete an author           |
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.author import AuthorCreate, AuthorUpdate, AuthorResponse
from app.crud import author as author_crud

router = APIRouter(prefix="/api/v1/authors", tags=["Authors"])


@router.post("/", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(payload: AuthorCreate, db: Session = Depends(get_db)):
    """Create a new author."""
    return author_crud.create_author(db, payload)


@router.get("/", response_model=list[AuthorResponse])
def list_authors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Return a paginated list of authors."""
    return author_crud.get_authors(db, skip=skip, limit=limit)


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(author_id: int, db: Session = Depends(get_db)):
    """Get a single author by ID."""
    author = author_crud.get_author(db, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


@router.patch("/{author_id}", response_model=AuthorResponse)
def update_author(author_id: int, payload: AuthorUpdate, db: Session = Depends(get_db)):
    """Update an existing author (partial update)."""
    author = author_crud.update_author(db, author_id, payload)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(author_id: int, db: Session = Depends(get_db)):
    """Delete an author by ID."""
    deleted = author_crud.delete_author(db, author_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Author not found")
