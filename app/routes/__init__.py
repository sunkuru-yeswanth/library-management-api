"""Routes package – collects all routers into one list for easy inclusion."""

from app.routes.author import router as author_router          # noqa: F401
from app.routes.book import router as book_router              # noqa: F401
from app.routes.borrow_record import router as borrow_router   # noqa: F401

all_routers = [author_router, book_router, borrow_router]
