"""
Library Management Application Package
=======================================
A clean, well-structured FastAPI application for managing a library system.

Architecture:
    app/
    ├── __init__.py          # This file
    ├── main.py              # FastAPI application entry point
    ├── config.py            # Application settings (loaded from .env)
    ├── database.py          # SQLAlchemy engine, session, and Base
    ├── models/              # SQLAlchemy ORM models  (database tables)
    │   ├── __init__.py
    │   ├── author.py
    │   ├── book.py
    │   └── borrow_record.py
    ├── schemas/             # Pydantic schemas       (request / response)
    │   ├── __init__.py
    │   ├── author.py
    │   ├── book.py
    │   └── borrow_record.py
    ├── crud/                # Database operations     (Create Read Update Delete)
    │   ├── __init__.py
    │   ├── author.py
    │   ├── book.py
    │   └── borrow_record.py
    └── routes/              # API endpoint routers
        ├── __init__.py
        ├── author.py
        ├── book.py
        └── borrow_record.py
"""
