"""CRUD package – re-export for convenience."""

from app.crud.author import (        # noqa: F401
    create_author,
    get_author,
    get_authors,
    update_author,
    delete_author,
)
from app.crud.book import (           # noqa: F401
    create_book,
    get_book,
    get_books,
    update_book,
    delete_book,
)
from app.crud.borrow_record import (  # noqa: F401
    borrow_book,
    return_book,
    get_borrow_records,
    get_borrow_record,
)
