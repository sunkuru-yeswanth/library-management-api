"""
Borrow Record Schemas
=====================
Pydantic models for Borrow Record endpoints.

• BorrowRecordCreate  – body of POST /borrow  (borrow a book)
• BorrowRecordReturn  – body of PATCH /borrow/{id}/return  (return a book)
• BorrowRecordResponse – shape returned to the client
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ── Request Schemas ───────────────────────────────────────────────────────────

class BorrowRecordCreate(BaseModel):
    """Fields required when borrowing a book."""
    book_id: int = Field(..., ge=1, examples=[1])
    borrower_name: str = Field(..., min_length=1, max_length=255, examples=["Alice Smith"])


class BorrowRecordReturn(BaseModel):
    """Empty body is fine – the return date is set server-side.
    Keeping this schema in case extra fields are needed later."""
    pass


# ── Response Schemas ──────────────────────────────────────────────────────────

class BorrowRecordResponse(BaseModel):
    """Shape returned to the client."""
    id: int
    book_id: int
    borrower_name: str
    borrow_date: datetime
    return_date: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
