"""
Borrow Record API Endpoints
============================
Prefix: ``/api/v1/borrow``

| Method | Path                | Description             |
|--------|---------------------|-------------------------|
| POST   | /                   | Borrow a book           |
| GET    | /                   | List borrow records     |
| GET    | /{record_id}        | Get one borrow record   |
| PATCH  | /{record_id}/return | Return a borrowed book  |
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.borrow_record import BorrowRecordCreate, BorrowRecordResponse
from app.crud import borrow_record as borrow_crud

router = APIRouter(prefix="/api/v1/borrow", tags=["Borrow Records"])


@router.post("/", response_model=BorrowRecordResponse, status_code=status.HTTP_201_CREATED)
def borrow_book(payload: BorrowRecordCreate, db: Session = Depends(get_db)):
    """Borrow a book from the library."""
    try:
        return borrow_crud.borrow_book(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/", response_model=list[BorrowRecordResponse])
def list_borrow_records(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Return a paginated list of borrow records (newest first)."""
    return borrow_crud.get_borrow_records(db, skip=skip, limit=limit)


@router.get("/{record_id}", response_model=BorrowRecordResponse)
def get_borrow_record(record_id: int, db: Session = Depends(get_db)):
    """Get a single borrow record by ID."""
    record = borrow_crud.get_borrow_record(db, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Borrow record not found")
    return record


@router.patch("/{record_id}/return", response_model=BorrowRecordResponse)
def return_book(record_id: int, db: Session = Depends(get_db)):
    """Return a borrowed book to the library."""
    try:
        record = borrow_crud.return_book(db, record_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not record:
        raise HTTPException(status_code=404, detail="Borrow record not found")
    return record
