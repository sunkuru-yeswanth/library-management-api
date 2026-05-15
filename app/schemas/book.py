"""
Book Schemas
============
Pydantic models for Book endpoints.

• BookCreate   – body of POST /books
• BookUpdate   – body of PATCH /books/{id}
• BookResponse – shape of every Book in a response (includes nested author)
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.author import AuthorResponse


# ── Request Schemas ───────────────────────────────────────────────────────────

class BookCreate(BaseModel):
    """Fields required to create a new book."""
    title: str = Field(..., min_length=1, max_length=500, examples=["Harry Potter and the Philosopher's Stone"])
    isbn: str = Field(..., min_length=10, max_length=13, examples=["9780747532699"])
    page_count: Optional[int] = Field(None, ge=1, examples=[223])
    author_id: int = Field(..., ge=1, examples=[1])


class BookUpdate(BaseModel):
    """Fields that can be updated (all optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    isbn: Optional[str] = Field(None, min_length=10, max_length=13)
    page_count: Optional[int] = Field(None, ge=1)
    author_id: Optional[int] = Field(None, ge=1)


# ── Response Schemas ──────────────────────────────────────────────────────────

class BookResponse(BaseModel):
    """Shape returned to the client — includes the nested author."""
    id: int
    title: str
    isbn: str
    page_count: Optional[int]
    available: bool
    author_id: int
    author: AuthorResponse
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
