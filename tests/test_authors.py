"""
Author API Tests
================
Tests for ``/api/v1/authors`` endpoints.
"""


class TestCreateAuthor:
    """POST /api/v1/authors/"""

    def test_create_author_success(self, client):
        response = client.post(
            "/api/v1/authors/",
            json={"name": "J. K. Rowling", "bio": "British novelist"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "J. K. Rowling"
        assert data["bio"] == "British novelist"
        assert "id" in data
        assert "created_at" in data

    def test_create_author_without_bio(self, client):
        response = client.post("/api/v1/authors/", json={"name": "George Orwell"})
        assert response.status_code == 201
        assert response.json()["bio"] is None

    def test_create_author_missing_name(self, client):
        response = client.post("/api/v1/authors/", json={})
        assert response.status_code == 422  # Validation error

    def test_create_author_empty_name(self, client):
        response = client.post("/api/v1/authors/", json={"name": ""})
        assert response.status_code == 422


class TestListAuthors:
    """GET /api/v1/authors/"""

    def test_list_authors_empty(self, client):
        response = client.get("/api/v1/authors/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_authors_with_data(self, client):
        client.post("/api/v1/authors/", json={"name": "Author A"})
        client.post("/api/v1/authors/", json={"name": "Author B"})
        response = client.get("/api/v1/authors/")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_list_authors_pagination(self, client):
        for i in range(5):
            client.post("/api/v1/authors/", json={"name": f"Author {i}"})
        response = client.get("/api/v1/authors/?skip=2&limit=2")
        assert response.status_code == 200
        assert len(response.json()) == 2


class TestGetAuthor:
    """GET /api/v1/authors/{author_id}"""

    def test_get_author_success(self, client):
        create = client.post("/api/v1/authors/", json={"name": "Test Author"})
        author_id = create.json()["id"]

        response = client.get(f"/api/v1/authors/{author_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Test Author"

    def test_get_author_not_found(self, client):
        response = client.get("/api/v1/authors/999")
        assert response.status_code == 404


class TestUpdateAuthor:
    """PATCH /api/v1/authors/{author_id}"""

    def test_update_author_name(self, client):
        create = client.post("/api/v1/authors/", json={"name": "Old Name"})
        author_id = create.json()["id"]

        response = client.patch(
            f"/api/v1/authors/{author_id}", json={"name": "New Name"}
        )
        assert response.status_code == 200
        assert response.json()["name"] == "New Name"

    def test_update_author_not_found(self, client):
        response = client.patch("/api/v1/authors/999", json={"name": "X"})
        assert response.status_code == 404


class TestDeleteAuthor:
    """DELETE /api/v1/authors/{author_id}"""

    def test_delete_author_success(self, client):
        create = client.post("/api/v1/authors/", json={"name": "To Delete"})
        author_id = create.json()["id"]

        response = client.delete(f"/api/v1/authors/{author_id}")
        assert response.status_code == 204

        # Confirm it's gone
        response = client.get(f"/api/v1/authors/{author_id}")
        assert response.status_code == 404

    def test_delete_author_not_found(self, client):
        response = client.delete("/api/v1/authors/999")
        assert response.status_code == 404
