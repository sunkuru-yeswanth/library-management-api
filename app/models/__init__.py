"""Models package – import all models here so Alembic / Base.metadata can find them."""

from app.models.author import Author          # noqa: F401
from app.models.book import Book              # noqa: F401
from app.models.borrow_record import BorrowRecord  # noqa: F401
