from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app import storage
from app.auth import require_librarian
from app.schemas import AuthorCreate, AuthorRead, AuthorUpdate, BookRead

router = APIRouter(prefix="/authors", tags=["authors"])


@router.get("", response_model=List[AuthorRead])
def list_authors(
    q: Optional[str] = Query(default=None, description="Поиск по имени"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    items = list(storage.authors_db.values())
    if q:
        items = [a for a in items if q.lower() in a["name"].lower()]
    return items[skip:skip + limit]


@router.get("/{author_id}", response_model=AuthorRead)
def get_author(author_id: int):
    author = storage.authors_db.get(author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Автор не найден")
    return author


@router.get("/{author_id}/books", response_model=List[BookRead])
def get_author_books(author_id: int):
    if author_id not in storage.authors_db:
        raise HTTPException(status_code=404, detail="Автор не найден")
    return [b for b in storage.books_db.values() if b["author_id"] == author_id]


@router.post("", response_model=AuthorRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_librarian)])
def create_author(data: AuthorCreate):
    author_id = storage.new_id("author")
    author = {"id": author_id, **data.model_dump()}
    storage.authors_db[author_id] = author
    return author


@router.patch("/{author_id}", response_model=AuthorRead, dependencies=[Depends(require_librarian)])
def update_author(author_id: int, data: AuthorUpdate):
    author = storage.authors_db.get(author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Автор не найден")
    author.update(data.model_dump(exclude_unset=True))
    return author


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_librarian)])
def delete_author(author_id: int):
    if author_id not in storage.authors_db:
        raise HTTPException(status_code=404, detail="Автор не найден")
    if any(b["author_id"] == author_id for b in storage.books_db.values()):
        raise HTTPException(status_code=409, detail="У автора есть книги, сначала удалите их")
    del storage.authors_db[author_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
