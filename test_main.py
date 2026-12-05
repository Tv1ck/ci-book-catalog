import unittest

from fastapi.testclient import TestClient

from main import BookCatalog, BookData, create_app

BOOK = {"title": "Місто", "author": "Валер'ян Підмогильний"}
UPDATED_BOOK = {"title": "Тигролови", "author": "Іван Багряний"}


class BookCatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog = BookCatalog()

    def test_add_and_find_book(self):
        book = self.catalog.add(BookData(**BOOK))
        self.assertEqual(book.id, 1)
        self.assertEqual(self.catalog.find(book.id), book)
        self.assertEqual(self.catalog.list_books(), [book])

    def test_update_keeps_id(self):
        book = self.catalog.add(BookData(**BOOK))
        updated = self.catalog.update(book.id, BookData(**UPDATED_BOOK))
        self.assertEqual(updated.id, book.id)
        self.assertEqual(updated.title, UPDATED_BOOK["title"])
        self.assertEqual(self.catalog.list_books(), [updated])

    def test_removed_id_is_not_reused(self):
        book = self.catalog.add(BookData(**BOOK))
        self.catalog.remove(book.id)
        self.assertEqual(self.catalog.list_books(), [])
        self.assertGreater(self.catalog.add(BookData(**BOOK)).id, book.id)

    def test_missing_book_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.catalog.find(1)
        with self.assertRaises(KeyError):
            self.catalog.update(1, BookData(**BOOK))
        with self.assertRaises(KeyError):
            self.catalog.remove(1)
        self.assertEqual(self.catalog.list_books(), [])


class BookApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())
        self.addCleanup(self.client.close)

    def test_crud(self):
        response = self.client.get("/api/books")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

        response = self.client.post("/api/books", json=BOOK)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.headers["content-type"].startswith("application/json"))
        book = response.json()
        self.assertEqual(book, {"id": 1, **BOOK})
        book_url = f"/api/books/{book['id']}"

        response = self.client.get(book_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), book)
        self.assertEqual(self.client.get("/api/books").json(), [book])

        response = self.client.put(book_url, json=UPDATED_BOOK)
        self.assertEqual(response.status_code, 200)
        updated = {"id": book["id"], **UPDATED_BOOK}
        self.assertEqual(response.json(), updated)
        self.assertEqual(self.client.get(book_url).json(), updated)

        response = self.client.delete(book_url)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.assertEqual(self.client.get(book_url).status_code, 404)
        self.assertEqual(self.client.get("/api/books").json(), [])

    def test_missing_book_returns_404(self):
        url = "/api/books/99"
        responses = [
            self.client.get(url),
            self.client.put(url, json=BOOK),
            self.client.delete(url),
        ]
        for response in responses:
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.json(), {"detail": "Книгу не знайдено"})

    def test_invalid_input_returns_422(self):
        self.assertEqual(self.client.post("/api/books", json={}).status_code, 422)
        invalid_book = {**BOOK, "title": "  "}
        self.assertEqual(
            self.client.post("/api/books", json=invalid_book).status_code, 422
        )
        book = self.client.post("/api/books", json=BOOK).json()
        url = f"/api/books/{book['id']}"
        self.assertEqual(self.client.put(url, json=invalid_book).status_code, 422)
        self.assertEqual(self.client.get(url).json(), book)

    def test_openapi_and_swagger(self):
        response = self.client.get("/openapi.json")
        self.assertEqual(response.status_code, 200)
        paths = response.json()["paths"]
        self.assertEqual(set(paths["/api/books"]), {"get", "post"})
        self.assertEqual(set(paths["/api/books/{book_id}"]), {"get", "put", "delete"})

        response = self.client.get("/docs")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Swagger UI", response.text)