"""
Author Schemas
==============
Pydantic models that define what data the API **accepts** and **returns**
for Author endpoints.

• AuthorCreate   – body of POST /authors
• AuthorUpdate   – body of PATCH /authors/{id}
• AuthorResponse – shape of every Author in a response
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ── Request Schemas ───────────────────────────────────────────────────────────

class AuthorCreate(BaseModel):
    """Fields required to create a new author."""
    name: str = Field(..., min_length=1, max_length=255, examples=["J. K. Rowling"])
    bio: Optional[str] = Field(None, examples=["British author best known for Harry Potter."])


class AuthorUpdate(BaseModel):
    """Fields that can be updated (all optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    bio: Optional[str] = None


# ── Response Schemas ──────────────────────────────────────────────────────────

class AuthorResponse(BaseModel):
    """Shape returned to the client."""
    id: int
    name: str
    bio: Optional[str]
    created_at: datetime

    # Allow reading attributes from ORM model instances directly
    model_config = ConfigDict(from_attributes=True)
