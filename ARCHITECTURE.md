# Library Management API – Architecture Deep Dive

## For Beginners & Interview Preparation

---

## Table of Contents

1. [What is this project?](#1-what-is-this-project)
2. [Technologies Used & Why](#2-technologies-used--why)
3. [Project Structure (The Blueprint)](#3-project-structure-the-blueprint)
4. [How a Request Flows Through the App](#4-how-a-request-flows-through-the-app)
5. [Layer-by-Layer Explanation](#5-layer-by-layer-explanation)
6. [File-to-File Routing Map](#6-file-to-file-routing-map)
7. [Why This Architecture?](#7-why-this-architecture)
8. [Interview Q&A](#8-interview-qa)

---

## 1. What is this project?

A **REST API** (like a waiter in a restaurant — you ask for something, it goes to the kitchen, and brings back what you need) that manages a library:

- **Authors** – People who write books
- **Books** – The actual books in the library
- **Borrow Records** – Who borrowed which book and when they returned it

You interact with it by sending HTTP requests (like visiting URLs) and getting JSON responses back.

---

## 2. Technologies Used & Why

| Technology | What it does | Real-world analogy |
|---|---|---|
| **FastAPI** | Web framework – handles HTTP requests | The **reception desk** of a hotel – receives guests and directs them |
| **SQLAlchemy** | ORM (Object Relational Mapper) – talks to the database using Python classes instead of raw SQL | A **translator** between Python and the database |
| **PostgreSQL** | The actual database that stores all data permanently | The **filing cabinet** where all records are stored |
| **Pydantic** | Validates incoming/outgoing data | A **security guard** checking if your ID is valid before letting you in |
| **Uvicorn** | ASGI server – runs the FastAPI app | The **building** that houses the reception desk |

### Why FastAPI over Flask/Django?

| Feature | FastAPI | Flask | Django |
|---|---|---|---|
| Speed | Very fast (async) | Slower | Moderate |
| Auto documentation | Yes (Swagger UI) | No (manual) | No (manual) |
| Data validation | Built-in (Pydantic) | Manual | Forms-based |
| Type hints | Required & enforced | Optional | Optional |
| Learning curve | Low | Low | High |

---

## 3. Project Structure (The Blueprint)

```
library_management/
│
├── app/                        ← THE APPLICATION
│   ├── __init__.py             ← "This folder is a Python package"
│   ├── main.py                 ← ENTRY POINT (starts the app)
│   ├── config.py               ← SETTINGS (database URL, app name)
│   ├── database.py             ← DATABASE CONNECTION setup
│   │
│   ├── models/                 ← LAYER 1: Database Tables
│   │   ├── author.py           ← "authors" table definition
│   │   ├── book.py             ← "books" table definition
│   │   └── borrow_record.py   ← "borrow_records" table definition
│   │
│   ├── schemas/                ← LAYER 2: Data Validation
│   │   ├── author.py           ← What data we accept/return for authors
│   │   ├── book.py             ← What data we accept/return for books
│   │   └── borrow_record.py   ← What data we accept/return for borrow records
│   │
│   ├── crud/                   ← LAYER 3: Business Logic
│   │   ├── author.py           ← Functions to create/read/update/delete authors
│   │   ├── book.py             ← Functions to create/read/update/delete books
│   │   └── borrow_record.py   ← Functions to borrow/return books
│   │
│   └── routes/                 ← LAYER 4: API Endpoints (URLs)
│       ├── __init__.py         ← Collects all routers
│       ├── author.py           ← /api/v1/authors/* endpoints
│       ├── book.py             ← /api/v1/books/* endpoints
│       └── borrow_record.py   ← /api/v1/borrow/* endpoints
│
├── tests/                      ← TEST SUITE
│   ├── conftest.py             ← Test setup (fake database)
│   ├── test_authors.py         ← Tests for author endpoints
│   ├── test_books.py           ← Tests for book endpoints
│   ├── test_borrow.py          ← Tests for borrow endpoints
│   └── test_health.py          ← Tests for health check
│
├── .env                        ← Environment variables (secrets)
├── requirements.txt            ← Python packages needed
└── README.md                   ← Project documentation
```

---

## 4. How a Request Flows Through the App

### Visual Flow Diagram

```
┌─────────┐     ┌─────────┐     ┌──────────┐     ┌──────────┐     ┌────────────┐
│  CLIENT │────▶│  ROUTES │────▶│  SCHEMAS │────▶│   CRUD   │────▶│  DATABASE  │
│ (User)  │◀────│ (URLs)  │◀────│(Validate)│◀────│ (Logic)  │◀────│(PostgreSQL)│
└─────────┘     └─────────┘     └──────────┘     └──────────┘     └────────────┘
    HTTP          FastAPI          Pydantic        SQLAlchemy         PostgreSQL
   Request        Router           Models          Functions           Tables
```

### Step-by-Step Example: "Create a new author"

```
User sends: POST http://localhost:8000/api/v1/authors/
Body: {"name": "J.K. Rowling", "bio": "British novelist"}
```

Here's what happens inside the app:

```
STEP 1: main.py
         ↓ (FastAPI receives the request)
         ↓ (Checks URL prefix: /api/v1/authors → go to author router)

STEP 2: routes/author.py → create_author()
         ↓ (FastAPI sees the function parameter "payload: AuthorCreate")
         ↓ (Automatically validates the request body)

STEP 3: schemas/author.py → AuthorCreate validates:
         ✓ "name" exists? Yes
         ✓ "name" length between 1-255? Yes (12 chars)
         ✓ "bio" is optional? Yes, and it's provided
         ↓ (Validation passed!)

STEP 4: routes/author.py calls → crud/author.py → create_author(db, payload)
         ↓ (Creates an Author object)
         ↓ (Adds it to the database session)
         ↓ (Commits the transaction)

STEP 5: database.py → Session talks to PostgreSQL
         ↓ INSERT INTO authors (name, bio) VALUES ('J.K. Rowling', 'British novelist')
         ↓ (Database stores the record and returns it with an auto-generated ID)

STEP 6: Response travels back up:
         crud → returns Author object
         routes → converts to AuthorResponse schema (JSON)
         FastAPI → sends HTTP 201 response to client

User receives:
{
    "id": 1,
    "name": "J.K. Rowling",
    "bio": "British novelist",
    "created_at": "2026-05-15T10:30:00"
}
```

---

## 5. Layer-by-Layer Explanation

### Layer 1: Models (`app/models/`) — "What does the database look like?"

Think of this as designing a **spreadsheet**. Each model defines a table with columns.

```python
# models/author.py - This becomes the "authors" TABLE in PostgreSQL

class Author(Base):
    __tablename__ = "authors"          # Table name in database

    id = Column(Integer, primary_key=True)  # Auto-incrementing ID
    name = Column(String(255), nullable=False, unique=True)
    bio = Column(Text, nullable=True)       # Optional
    created_at = Column(DateTime, default=now)

    # Relationship: One author has MANY books
    books = relationship("Book", back_populates="author")
```

**In plain English:** "An author has an ID, a name, an optional bio, and a creation date. One author can have multiple books."

---

### Layer 2: Schemas (`app/schemas/`) — "What data do we accept and return?"

Think of this as a **form** you fill out. It defines what fields are required and what format they must be in.

```python
# schemas/author.py

class AuthorCreate(BaseModel):
    """What the user MUST send to create an author"""
    name: str           # Required
    bio: Optional[str]  # Optional

class AuthorResponse(BaseModel):
    """What we SEND BACK to the user"""
    id: int
    name: str
    bio: Optional[str]
    created_at: datetime
```

**Why separate Create vs Response?**
- When creating, the user doesn't know the `id` or `created_at` (those are auto-generated)
- When responding, we include everything

---

### Layer 3: CRUD (`app/crud/`) — "How do we talk to the database?"

CRUD = **C**reate, **R**ead, **U**pdate, **D**elete — the four basic operations.

```python
# crud/author.py

def create_author(db: Session, payload: AuthorCreate) -> Author:
    author = Author(**payload.model_dump())  # Convert schema → model
    db.add(author)                           # Stage the insert
    db.commit()                              # Execute in database
    db.refresh(author)                       # Get back the ID
    return author

def get_author(db: Session, author_id: int):
    return db.query(Author).filter(Author.id == author_id).first()
```

**In plain English:** "Take the validated data, put it in the database, and give back the result."

---

### Layer 4: Routes (`app/routes/`) — "What URLs exist and what do they do?"

This is what the outside world sees. Each route maps a **URL + HTTP method** to a function.

```python
# routes/author.py

router = APIRouter(prefix="/api/v1/authors", tags=["Authors"])

@router.post("/", status_code=201)           # POST /api/v1/authors/
def create_author(payload: AuthorCreate, db: Session = Depends(get_db)):
    return author_crud.create_author(db, payload)

@router.get("/{author_id}")                  # GET /api/v1/authors/5
def get_author(author_id: int, db: Session = Depends(get_db)):
    author = author_crud.get_author(db, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author
```

**In plain English:** "When someone visits `/api/v1/authors/`, validate their data, call the CRUD function, and return the result."

---

### The Glue: `main.py` and `database.py`

**`database.py`** — Sets up the connection to PostgreSQL:
```python
engine = create_engine(DATABASE_URL)        # Open connection to PostgreSQL
SessionLocal = sessionmaker(bind=engine)    # Factory for database sessions
Base = declarative_base()                   # Parent class for all models

def get_db():
    """Give each request its own database session, close it when done"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**`main.py`** — Ties everything together:
```python
app = FastAPI(title="Library Management API")

# Register all route files
for router in all_routers:
    app.include_router(router)
```

---

## 6. File-to-File Routing Map

### How files connect to each other:

```
main.py
  ├── imports config.py (settings)
  ├── imports database.py (engine, Base)
  └── imports routes/__init__.py (all_routers)
        ├── routes/author.py
        │     ├── imports database.py → get_db (dependency injection)
        │     ├── imports schemas/author.py → AuthorCreate, AuthorUpdate, AuthorResponse
        │     └── imports crud/author.py → create_author, get_author, etc.
        │           ├── imports models/author.py → Author (ORM class)
        │           └── imports schemas/author.py → AuthorCreate, AuthorUpdate
        │
        ├── routes/book.py
        │     ├── imports database.py → get_db
        │     ├── imports schemas/book.py → BookCreate, BookUpdate, BookResponse
        │     └── imports crud/book.py → create_book, get_book, etc.
        │           ├── imports models/book.py → Book
        │           └── imports schemas/book.py → BookCreate, BookUpdate
        │
        └── routes/borrow_record.py
              ├── imports database.py → get_db
              ├── imports schemas/borrow_record.py → BorrowRecordCreate, BorrowRecordResponse
              └── imports crud/borrow_record.py → borrow_book, return_book, etc.
                    ├── imports models/book.py → Book
                    └── imports models/borrow_record.py → BorrowRecord
```

### URL Routing Map:

| URL Pattern | HTTP Method | File | Function | What it does |
|---|---|---|---|---|
| `/health` | GET | main.py | health_check() | Check if API is running |
| `/api/v1/authors/` | POST | routes/author.py | create_author() | Add new author |
| `/api/v1/authors/` | GET | routes/author.py | list_authors() | Get all authors |
| `/api/v1/authors/{id}` | GET | routes/author.py | get_author() | Get one author |
| `/api/v1/authors/{id}` | PATCH | routes/author.py | update_author() | Edit an author |
| `/api/v1/authors/{id}` | DELETE | routes/author.py | delete_author() | Remove an author |
| `/api/v1/books/` | POST | routes/book.py | create_book() | Add new book |
| `/api/v1/books/` | GET | routes/book.py | list_books() | Get all books |
| `/api/v1/books/{id}` | GET | routes/book.py | get_book() | Get one book |
| `/api/v1/books/{id}` | PATCH | routes/book.py | update_book() | Edit a book |
| `/api/v1/books/{id}` | DELETE | routes/book.py | delete_book() | Remove a book |
| `/api/v1/borrow/` | POST | routes/borrow_record.py | borrow_book() | Borrow a book |
| `/api/v1/borrow/` | GET | routes/borrow_record.py | list_borrow_records() | See all borrows |
| `/api/v1/borrow/{id}` | GET | routes/borrow_record.py | get_borrow_record() | Get one record |
| `/api/v1/borrow/{id}/return` | PATCH | routes/borrow_record.py | return_book() | Return a book |

---

## 7. Why This Architecture?

### The "Separation of Concerns" Principle

Each layer has **ONE job**:

| Layer | Job | If it breaks... |
|---|---|---|
| Routes | Handle HTTP (status codes, errors) | Only the URL changes |
| Schemas | Validate data format | Only validation rules change |
| CRUD | Database queries | Only queries change |
| Models | Define table structure | Only table schema changes |

### Benefits:

1. **Easy to test** — You can test CRUD functions without starting the web server
2. **Easy to change** — Switch from PostgreSQL to MySQL? Only change `database.py`
3. **Easy to read** — New developer? Look at routes to see all URLs, look at models to see the database
4. **Easy to scale** — Need a new feature? Add a model, schema, crud, and route file

### Why NOT put everything in one file?

Imagine a 2000-line file with database code, validation, and HTTP handling all mixed together. Finding a bug would be like finding a needle in a haystack. With this architecture, if there's a database bug, you look in `crud/`. If there's a validation bug, you look in `schemas/`.

---

## 8. Interview Q&A

### Q1: "What is FastAPI and why did you choose it?"

> FastAPI is a modern Python web framework for building REST APIs. I chose it because:
> - It auto-generates Swagger documentation (saves time)
> - Built-in request validation using Pydantic (fewer bugs)
> - Async support makes it very performant
> - Type hints make the code self-documenting

---

### Q2: "What is SQLAlchemy? Why not write raw SQL?"

> SQLAlchemy is an ORM (Object Relational Mapper). Instead of writing:
> ```sql
> INSERT INTO authors (name, bio) VALUES ('Tolkien', 'British author');
> ```
> I write:
> ```python
> author = Author(name="Tolkien", bio="British author")
> db.add(author)
> db.commit()
> ```
> Benefits:
> - **Security**: Prevents SQL injection attacks automatically
> - **Portability**: Switch databases (PostgreSQL → MySQL) without rewriting queries
> - **Readability**: Python objects are easier to work with than string queries
> - **Relationships**: Automatically handles JOINs through Python attributes

---

### Q3: "What is Dependency Injection? Explain `Depends(get_db)`"

> Dependency Injection means "don't create what you need — ask for it to be given to you."
>
> ```python
> def create_author(db: Session = Depends(get_db)):
> ```
>
> This says: "I need a database session. FastAPI, please create one for me, give it to me, and clean it up when I'm done."
>
> **Why?** In tests, I can inject a FAKE database (SQLite) instead of the real one (PostgreSQL). The route function doesn't know or care which database it's using.

---

### Q4: "What are Pydantic schemas and why have separate Create vs Response?"

> Pydantic schemas validate data at the API boundary.
>
> **Separate schemas because the data is different:**
> - `AuthorCreate`: User sends `{name, bio}` — they don't know the ID yet
> - `AuthorResponse`: We return `{id, name, bio, created_at}` — now the ID exists
> - `AuthorUpdate`: All fields optional — user might only update the bio
>
> This prevents users from setting fields they shouldn't (like `id` or `created_at`).

---

### Q5: "How do you handle errors?"

> - **404 Not Found**: When a resource doesn't exist (checked in routes)
> - **422 Validation Error**: Pydantic auto-returns this for bad input
> - **400 Bad Request**: Business logic errors (e.g., borrowing an already-borrowed book)
>
> ```python
> if not author:
>     raise HTTPException(status_code=404, detail="Author not found")
> ```

---

### Q6: "How does the borrow/return system work?"

> **Borrowing:**
> 1. Check if book exists → if not, return error
> 2. Check if book is available → if not, return "not available" error
> 3. Set `book.available = False`
> 4. Create a BorrowRecord with `borrow_date = now, return_date = NULL`
>
> **Returning:**
> 1. Find the borrow record by ID
> 2. Check it hasn't already been returned → if yes, return error
> 3. Set `record.return_date = now`
> 4. Set `book.available = True`
>
> This ensures a book can't be borrowed by two people simultaneously.

---

### Q7: "How do you test without a real database?"

> I use an **in-memory SQLite database** for tests:
> ```python
> # In conftest.py
> test_engine = create_engine("sqlite://")  # In-memory, disappears after test
> ```
> Then I override FastAPI's `get_db` dependency to return a test session instead of a PostgreSQL session. Each test gets fresh tables (created before, dropped after).
>
> This means: Tests are fast, isolated, and don't need PostgreSQL installed.

---

### Q8: "What is `relationship()` in SQLAlchemy?"

> It defines how tables connect. For example:
> ```python
> # In Author model
> books = relationship("Book", back_populates="author")
> ```
> This means: "An author has many books. When I access `author.books`, SQLAlchemy automatically runs a JOIN query and gives me all books by that author."
>
> `back_populates` creates a two-way link: `author.books` gives books, `book.author` gives the author.

---

### Q9: "What does `cascade='all, delete-orphan'` mean?"

> It means: "If I delete an author, automatically delete all their books too."
>
> Without cascade, deleting an author would leave "orphan" books pointing to a non-existent author ID (a foreign key violation).

---

### Q10: "Why `/api/v1/` prefix?"

> **API versioning**. If I need to make breaking changes later, I create `/api/v2/` endpoints while keeping `/api/v1/` working. Clients using v1 don't break.

---

### Q11: "What happens when the app starts?"

> 1. `config.py` reads `.env` file (database URL, app name)
> 2. `database.py` creates the SQLAlchemy engine (connection pool to PostgreSQL)
> 3. `main.py` creates the FastAPI app and registers all routers
> 4. The `lifespan` function runs `Base.metadata.create_all()` → creates tables if they don't exist
> 5. Uvicorn starts listening on port 8000

---

### Q12: "How would you deploy this to production?"

> 1. Use **Alembic** for database migrations (instead of `create_all`)
> 2. Use **Docker** to containerize the app
> 3. Use **environment variables** for secrets (already done via `.env`)
> 4. Use a **reverse proxy** (Nginx) in front of Uvicorn
> 5. Run multiple Uvicorn **workers** for concurrency
> 6. Add **authentication** (JWT tokens) before going live

---

## Summary Cheat Sheet

```
User Request → FastAPI (main.py)
                  ↓
              Routes (which URL?)
                  ↓
              Schemas (is the data valid?)
                  ↓
              CRUD (what database operation?)
                  ↓
              Models (what table/columns?)
                  ↓
              Database (execute query)
                  ↓
              Response travels back up
                  ↓
User gets JSON response
```

**Remember:** Data flows DOWN through the layers (request) and back UP (response). Each layer only talks to the one directly below it.
