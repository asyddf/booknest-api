from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app import storage
from app.auth import get_current_user
from app.schemas import BookRead

router = APIRouter(prefix="/me/wishlist", tags=["wishlist"])


@router.get("", response_model=List[BookRead])
def my_wishlist(user=Depends(get_current_user)):
    return [storage.books_db[i] for i in user["wishlist"] if i in storage.books_db]


@router.post("/{book_id}", status_code=status.HTTP_201_CREATED)
def add_to_wishlist(book_id: int, user=Depends(get_current_user)):
    if book_id not in storage.books_db:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    if book_id in user["wishlist"]:
        raise HTTPException(status_code=409, detail="Книга уже в списке")
    user["wishlist"].append(book_id)
    return {"book_id": book_id}


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_wishlist(book_id: int, user=Depends(get_current_user)):
    if book_id not in user["wishlist"]:
        raise HTTPException(status_code=404, detail="Книги нет в списке")
    user["wishlist"].remove(book_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
