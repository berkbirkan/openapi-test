import os
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn


class BookCreate(BaseModel):
    title: str
    author: str
    year: Optional[int] = None


class Book(BookCreate):
    id: int


app = FastAPI(title="Kitap API", description="Basit CRUD kitap API'si (FastAPI)", version="1.0.0")

# In-memory data store
books: List[Book] = [
    Book(id=1, title="1984", author="George Orwell", year=1949),
    Book(id=2, title="The Pragmatic Programmer", author="Andrew Hunt", year=1999),
]


@app.get("/books", response_model=List[Book], summary="Tüm kitapları listele")
def list_books() -> List[Book]:
    return books


@app.get("/books/{book_id}", response_model=Book, summary="Tek kitap getir")
def get_book(book_id: int) -> Book:
    for book in books:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


@app.post("/books", response_model=Book, status_code=201, summary="Yeni kitap oluştur")
def create_book(payload: BookCreate) -> Book:
    new_id = max([b.id for b in books], default=0) + 1
    book = Book(id=new_id, **payload.dict())
    books.append(book)
    return book


@app.put("/books/{book_id}", response_model=Book, summary="Kitap güncelle")
def update_book(book_id: int, payload: BookCreate) -> Book:
    for idx, book in enumerate(books):
        if book.id == book_id:
            updated = Book(id=book_id, **payload.dict())
            books[idx] = updated
            return updated
    raise HTTPException(status_code=404, detail="Book not found")


@app.delete("/books/{book_id}", status_code=204, summary="Kitap sil")
def delete_book(book_id: int) -> None:
    for idx, book in enumerate(books):
        if book.id == book_id:
            books.pop(idx)
            return None
    raise HTTPException(status_code=404, detail="Book not found")


# FastAPI otomatik olarak OpenAPI şemasını /openapi.json altında, Swagger UI'ı /docs altında,
# ReDoc'u ise /redoc altında sunar.

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8031")),
        reload=True,
    )
