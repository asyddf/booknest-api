from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app import storage
from app.auth import require_librarian
from app.schemas import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["books"])

SORT_FIELDS = {"title", "year", "rating"}


def check_author(author_id):
    if author_id not in storage.authors_db:
        raise HTTPException(status_code=404, detail="Автор не найден")


@router.get("", response_model=List[BookRead])
def list_books(
    q: Optional[str] = Query(default=None, description="Поиск по названию"),
    genre: Optional[str] = Query(default=None, description="Жанр"),
    author_id: Optional[int] = Query(default=None, ge=1),
    available: Optional[bool] = Query(default=None, description="Только доступные"),
    sort_by: str = Query(default="title", description="title, year или rating"),
    desc: bool = Query(default=False, description="По убыванию"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    if sort_by not in SORT_FIELDS:
        raise HTTPException(status_code=400, detail="sort_by: title, year или rating")
    items = list(storage.books_db.values())
    if q:
        items = [b for b in items if q.lower() in b["title"].lower()]
    if genre:
        items = [b for b in items if b["genre"].lower() == genre.lower()]
    if author_id is not None:
        items = [b for b in items if b["author_id"] == author_id]
    if available is not None:
        items = [b for b in items if b["available"] == available]
    items.sort(key=lambda b: b[sort_by], reverse=desc)
    return items[skip:skip + limit]


@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: int):
    book = storage.books_db.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return book


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_librarian)])
def create_book(data: BookCreate):
    check_author(data.author_id)
    book_id = storage.new_id("book")
    book = {"id": book_id, **data.model_dump()}
    storage.books_db[book_id] = book
    return book


@router.patch("/{book_id}", response_model=BookRead, dependencies=[Depends(require_librarian)])
def update_book(book_id: int, data: BookUpdate):
    book = storage.books_db.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    changes = data.model_dump(exclude_unset=True)
    if "author_id" in changes:
        check_author(changes["author_id"])
    book.update(changes)
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_librarian)])
def delete_book(book_id: int):
    if book_id not in storage.books_db:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    del storage.books_db[book_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
