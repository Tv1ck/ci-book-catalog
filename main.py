from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field


class BookData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1)
    author: str = Field(min_length=1)


class Book(BookData):
    id: int


class BookCatalog:
    def __init__(self):
        self.books: dict[int, Book] = {}
        self.next_id = 1

    def list_books(self) -> list[Book]:
        return list(self.books.values())

    def find(self, book_id: int) -> Book:
        return self.books[book_id]

    def add(self, data: BookData) -> Book:
        book = Book(id=self.next_id, title=data.title, author=data.author)
        self.books[book.id] = book
        self.next_id += 1
        return book

    def update(self, book_id: int, data: BookData) -> Book:
        self.find(book_id)
        book = Book(id=book_id, title=data.title, author=data.author)
        self.books[book_id] = book
        return book

    def remove(self, book_id: int) -> None:
        del self.books[book_id]


def create_app() -> FastAPI:
    app = FastAPI(title="Каталог книг", version="1.0.0")
    catalog = BookCatalog()

    @app.get("/api/books", summary="Отримати список книг")
    async def list_books() -> list[Book]:
        return catalog.list_books()

    @app.get(
        "/api/books/{book_id}",
        summary="Отримати книгу",
        responses={404: {"description": "Книгу не знайдено"}},
    )
    async def get_book(book_id: int) -> Book:
        try:
            return catalog.find(book_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="Книгу не знайдено") from None

    @app.post(
        "/api/books",
        status_code=status.HTTP_201_CREATED,
        summary="Додати книгу",
    )
    async def create_book(data: BookData) -> Book:
        return catalog.add(data)

    @app.put(
        "/api/books/{book_id}",
        summary="Оновити книгу",
        responses={404: {"description": "Книгу не знайдено"}},
    )
    async def update_book(book_id: int, data: BookData) -> Book:
        try:
            return catalog.update(book_id, data)
        except KeyError:
            raise HTTPException(status_code=404, detail="Книгу не знайдено") from None

    @app.delete(
        "/api/books/{book_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        summary="Видалити книгу",
        responses={404: {"description": "Книгу не знайдено"}},
    )
    async def delete_book(book_id: int) -> None:
        try:
            catalog.remove(book_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="Книгу не знайдено") from None

    return app


app = create_app()