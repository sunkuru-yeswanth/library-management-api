"""
Borrow Record API Tests
=======================
Tests for ``/api/v1/borrow`` endpoints.
"""


def _setup_book(client, title="Test Book", isbn="1234567890"):
    """Helper: create an author + book and return the book ID."""
    author = client.post("/api/v1/authors/", json={"name": f"Author for {title}"})
    book = client.post(
        "/api/v1/books/",
        json={"title": title, "isbn": isbn, "author_id": author.json()["id"]},
    )
    return book.json()["id"]


class TestBorrowBook:
    """POST /api/v1/borrow/"""

    def test_borrow_book_success(self, client):
        book_id = _setup_book(client)
        response = client.post(
            "/api/v1/borrow/",
            json={"book_id": book_id, "borrower_name": "Alice Smith"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["book_id"] == book_id
        assert data["borrower_name"] == "Alice Smith"
        assert data["return_date"] is None

        # The book should now be unavailable
        book = client.get(f"/api/v1/books/{book_id}")
        assert book.json()["available"] is False

    def test_borrow_already_borrowed_book(self, client):
        book_id = _setup_book(client)
        client.post(
            "/api/v1/borrow/",
            json={"book_id": book_id, "borrower_name": "Alice"},
        )
        # Try to borrow the same book again
        response = client.post(
            "/api/v1/borrow/",
            json={"book_id": book_id, "borrower_name": "Bob"},
        )
        assert response.status_code == 400
        assert "not available" in response.json()["detail"]

    def test_borrow_nonexistent_book(self, client):
        response = client.post(
            "/api/v1/borrow/",
            json={"book_id": 999, "borrower_name": "Alice"},
        )
        assert response.status_code == 400
        assert "not found" in response.json()["detail"]

    def test_borrow_missing_borrower_name(self, client):
        book_id = _setup_book(client)
        response = client.post("/api/v1/borrow/", json={"book_id": book_id})
        assert response.status_code == 422


class TestReturnBook:
    """PATCH /api/v1/borrow/{record_id}/return"""

    def test_return_book_success(self, client):
        book_id = _setup_book(client)
        borrow = client.post(
            "/api/v1/borrow/",
            json={"book_id": book_id, "borrower_name": "Alice"},
        )
        record_id = borrow.json()["id"]

        response = client.patch(f"/api/v1/borrow/{record_id}/return")
        assert response.status_code == 200
        assert response.json()["return_date"] is not None

        # The book should be available again
        book = client.get(f"/api/v1/books/{book_id}")
        assert book.json()["available"] is True

    def test_return_already_returned(self, client):
        book_id = _setup_book(client)
        borrow = client.post(
            "/api/v1/borrow/",
            json={"book_id": book_id, "borrower_name": "Alice"},
        )
        record_id = borrow.json()["id"]

        # Return once
        client.patch(f"/api/v1/borrow/{record_id}/return")
        # Try to return again
        response = client.patch(f"/api/v1/borrow/{record_id}/return")
        assert response.status_code == 400
        assert "already been returned" in response.json()["detail"]

    def test_return_nonexistent_record(self, client):
        response = client.patch("/api/v1/borrow/999/return")
        assert response.status_code == 404


class TestListBorrowRecords:
    """GET /api/v1/borrow/"""

    def test_list_borrow_records_empty(self, client):
        response = client.get("/api/v1/borrow/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_borrow_records_with_data(self, client):
        book_id = _setup_book(client)
        client.post(
            "/api/v1/borrow/",
            json={"book_id": book_id, "borrower_name": "Alice"},
        )
        response = client.get("/api/v1/borrow/")
        assert len(response.json()) == 1


class TestGetBorrowRecord:
    """GET /api/v1/borrow/{record_id}"""

    def test_get_borrow_record_success(self, client):
        book_id = _setup_book(client)
        borrow = client.post(
            "/api/v1/borrow/",
            json={"book_id": book_id, "borrower_name": "Alice"},
        )
        record_id = borrow.json()["id"]

        response = client.get(f"/api/v1/borrow/{record_id}")
        assert response.status_code == 200
        assert response.json()["borrower_name"] == "Alice"

    def test_get_borrow_record_not_found(self, client):
        response = client.get("/api/v1/borrow/999")
        assert response.status_code == 404
