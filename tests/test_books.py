"""
Book API Tests
==============
Tests for ``/api/v1/books`` endpoints.
"""


def _create_author(client, name="Test Author"):
    """Helper: create an author and return its ID."""
    resp = client.post("/api/v1/authors/", json={"name": name})
    return resp.json()["id"]


class TestCreateBook:
    """POST /api/v1/books/"""

    def test_create_book_success(self, client):
        author_id = _create_author(client)
        response = client.post(
            "/api/v1/books/",
            json={
                "title": "Harry Potter",
                "isbn": "9780747532699",
                "page_count": 223,
                "author_id": author_id,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Harry Potter"
        assert data["isbn"] == "9780747532699"
        assert data["available"] is True
        assert data["author"]["id"] == author_id

    def test_create_book_missing_fields(self, client):
        response = client.post("/api/v1/books/", json={"title": "Incomplete"})
        assert response.status_code == 422

    def test_create_book_invalid_isbn(self, client):
        author_id = _create_author(client)
        response = client.post(
            "/api/v1/books/",
            json={"title": "Bad ISBN", "isbn": "123", "author_id": author_id},
        )
        assert response.status_code == 422  # isbn too short


class TestListBooks:
    """GET /api/v1/books/"""

    def test_list_books_empty(self, client):
        response = client.get("/api/v1/books/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_books_with_data(self, client):
        author_id = _create_author(client)
        client.post(
            "/api/v1/books/",
            json={"title": "Book A", "isbn": "1234567890", "author_id": author_id},
        )
        client.post(
            "/api/v1/books/",
            json={"title": "Book B", "isbn": "1234567891", "author_id": author_id},
        )
        response = client.get("/api/v1/books/")
        assert len(response.json()) == 2

    def test_list_books_available_only(self, client):
        author_id = _create_author(client)
        client.post(
            "/api/v1/books/",
            json={"title": "Available", "isbn": "1234567890", "author_id": author_id},
        )
        # Borrow the second book to make it unavailable
        book_resp = client.post(
            "/api/v1/books/",
            json={"title": "Borrowed", "isbn": "1234567891", "author_id": author_id},
        )
        client.post(
            "/api/v1/borrow/",
            json={"book_id": book_resp.json()["id"], "borrower_name": "Alice"},
        )

        response = client.get("/api/v1/books/?available_only=true")
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Available"


class TestGetBook:
    """GET /api/v1/books/{book_id}"""

    def test_get_book_success(self, client):
        author_id = _create_author(client)
        create = client.post(
            "/api/v1/books/",
            json={"title": "My Book", "isbn": "1234567890", "author_id": author_id},
        )
        book_id = create.json()["id"]

        response = client.get(f"/api/v1/books/{book_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "My Book"

    def test_get_book_not_found(self, client):
        response = client.get("/api/v1/books/999")
        assert response.status_code == 404


class TestUpdateBook:
    """PATCH /api/v1/books/{book_id}"""

    def test_update_book_title(self, client):
        author_id = _create_author(client)
        create = client.post(
            "/api/v1/books/",
            json={"title": "Old Title", "isbn": "1234567890", "author_id": author_id},
        )
        book_id = create.json()["id"]

        response = client.patch(
            f"/api/v1/books/{book_id}", json={"title": "New Title"}
        )
        assert response.status_code == 200
        assert response.json()["title"] == "New Title"

    def test_update_book_not_found(self, client):
        response = client.patch("/api/v1/books/999", json={"title": "X"})
        assert response.status_code == 404


class TestDeleteBook:
    """DELETE /api/v1/books/{book_id}"""

    def test_delete_book_success(self, client):
        author_id = _create_author(client)
        create = client.post(
            "/api/v1/books/",
            json={"title": "Delete Me", "isbn": "1234567890", "author_id": author_id},
        )
        book_id = create.json()["id"]

        response = client.delete(f"/api/v1/books/{book_id}")
        assert response.status_code == 204

    def test_delete_book_not_found(self, client):
        response = client.delete("/api/v1/books/999")
        assert response.status_code == 404
