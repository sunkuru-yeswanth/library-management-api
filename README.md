# 📚 Library Management API

A clean, well-documented **REST API** for managing a library, built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL**.

---

## Architecture

```
library_management/
│
├── app/                          # Application package
│   ├── __init__.py               # Package docstring & architecture overview
│   ├── main.py                   # FastAPI app entry point
│   ├── config.py                 # Settings loaded from .env
│   ├── database.py               # SQLAlchemy engine, session, Base
│   │
│   ├── models/                   # ORM models (database tables)
│   │   ├── author.py             # Author table
│   │   ├── book.py               # Book table
│   │   └── borrow_record.py      # BorrowRecord table
│   │
│   ├── schemas/                  # Pydantic schemas (request/response)
│   │   ├── author.py             # AuthorCreate, AuthorUpdate, AuthorResponse
│   │   ├── book.py               # BookCreate, BookUpdate, BookResponse
│   │   └── borrow_record.py      # BorrowRecordCreate, BorrowRecordResponse
│   │
│   ├── crud/                     # Database operations (business logic)
│   │   ├── author.py             # create, read, update, delete authors
│   │   ├── book.py               # create, read, update, delete books
│   │   └── borrow_record.py      # borrow, return, list records
│   │
│   └── routes/                   # API endpoint routers
│       ├── author.py             # /api/v1/authors
│       ├── book.py               # /api/v1/books
│       └── borrow_record.py      # /api/v1/borrow
│
├── tests/                        # Test suite
│   ├── conftest.py               # Fixtures (in-memory SQLite DB)
│   ├── test_authors.py           # Author endpoint tests
│   ├── test_books.py             # Book endpoint tests
│   ├── test_borrow.py            # Borrow/return tests
│   └── test_health.py            # Health check test
│
├── .env                          # Environment variables (local)
├── .env.example                  # Template for .env
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

### Design Principles

| Layer      | Responsibility                            | Depends On     |
|------------|-------------------------------------------|----------------|
| **Routes** | HTTP handling, validation, status codes    | CRUD, Schemas  |
| **CRUD**   | Database queries, business rules           | Models         |
| **Schemas**| Data validation & serialization (Pydantic) | —              |
| **Models** | Table definitions (SQLAlchemy ORM)         | Database       |

Each layer only talks to the layer below it → easy to test, easy to understand.

---

## Data Model

```
┌──────────────┐       ┌──────────────┐       ┌──────────────────┐
│   authors    │       │    books     │       │  borrow_records  │
├──────────────┤       ├──────────────┤       ├──────────────────┤
│ id      (PK) │──┐    │ id      (PK) │──┐    │ id          (PK) │
│ name         │  └───▶│ author_id(FK)│  └───▶│ book_id     (FK) │
│ bio          │       │ title        │       │ borrower_name    │
│ created_at   │       │ isbn         │       │ borrow_date      │
└──────────────┘       │ page_count   │       │ return_date      │
                       │ available    │       └──────────────────┘
                       │ created_at   │
                       └──────────────┘
```

**Relationships:**
- One Author → Many Books
- One Book → Many Borrow Records

---

## Prerequisites

- **Python 3.10+**
- **PostgreSQL** running locally (or update `DATABASE_URL` in `.env`)

---

## Quick Start

### 1. Clone & install dependencies

```bash
cd library_management
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure the database

Edit `.env` to match your PostgreSQL credentials:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/library_db
```

Create the database in PostgreSQL:

```sql
CREATE DATABASE library_db;
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The API is now running at **http://localhost:8000**.

### 4. Explore the docs

| URL                              | Description              |
|----------------------------------|--------------------------|
| http://localhost:8000/docs       | Swagger UI (interactive) |
| http://localhost:8000/redoc      | ReDoc (read-only)        |
| http://localhost:8000/health     | Health check             |

---

## API Endpoints

### Authors (`/api/v1/authors`)

| Method   | Path                   | Description           |
|----------|------------------------|-----------------------|
| `POST`   | `/api/v1/authors/`     | Create a new author   |
| `GET`    | `/api/v1/authors/`     | List all authors      |
| `GET`    | `/api/v1/authors/{id}` | Get author by ID      |
| `PATCH`  | `/api/v1/authors/{id}` | Update an author      |
| `DELETE` | `/api/v1/authors/{id}` | Delete an author      |

### Books (`/api/v1/books`)

| Method   | Path                 | Description                      |
|----------|----------------------|----------------------------------|
| `POST`   | `/api/v1/books/`     | Add a new book                   |
| `GET`    | `/api/v1/books/`     | List books (`?available_only=true`) |
| `GET`    | `/api/v1/books/{id}` | Get book by ID                   |
| `PATCH`  | `/api/v1/books/{id}` | Update a book                    |
| `DELETE` | `/api/v1/books/{id}` | Delete a book                    |

### Borrow Records (`/api/v1/borrow`)

| Method   | Path                            | Description            |
|----------|---------------------------------|------------------------|
| `POST`   | `/api/v1/borrow/`               | Borrow a book          |
| `GET`    | `/api/v1/borrow/`               | List borrow records    |
| `GET`    | `/api/v1/borrow/{id}`           | Get a borrow record    |
| `PATCH`  | `/api/v1/borrow/{id}/return`    | Return a borrowed book |

---

## Example Usage (curl)

```bash
# Create an author
curl -X POST http://localhost:8000/api/v1/authors/ \
  -H "Content-Type: application/json" \
  -d '{"name": "J. K. Rowling", "bio": "British novelist"}'

# Add a book
curl -X POST http://localhost:8000/api/v1/books/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Harry Potter", "isbn": "9780747532699", "page_count": 223, "author_id": 1}'

# Borrow the book
curl -X POST http://localhost:8000/api/v1/borrow/ \
  -H "Content-Type: application/json" \
  -d '{"book_id": 1, "borrower_name": "Alice Smith"}'

# Return the book
curl -X PATCH http://localhost:8000/api/v1/borrow/1/return
```

---

## Running Tests

Tests use an **in-memory SQLite** database — no PostgreSQL needed!

```bash
pytest -v
```

Expected output:

```
tests/test_authors.py::TestCreateAuthor::test_create_author_success       PASSED
tests/test_authors.py::TestCreateAuthor::test_create_author_without_bio   PASSED
tests/test_authors.py::TestListAuthors::test_list_authors_empty           PASSED
...
tests/test_borrow.py::TestReturnBook::test_return_book_success            PASSED
tests/test_health.py::TestHealthCheck::test_health_endpoint               PASSED
```

---

## Tech Stack

| Technology   | Purpose                     |
|--------------|-----------------------------|
| FastAPI      | Web framework               |
| SQLAlchemy   | ORM & database toolkit      |
| PostgreSQL   | Production database         |
| Pydantic     | Data validation             |
| Uvicorn      | ASGI server                 |
| Pytest       | Testing framework           |
| SQLite       | In-memory test database     |
