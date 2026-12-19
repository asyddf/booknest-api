from typing import Optional

from pydantic import BaseModel, Field


class AuthorBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    country: Optional[str] = Field(default=None, max_length=60)


class AuthorCreate(AuthorBase):
    pass


class AuthorUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    country: Optional[str] = Field(default=None, max_length=60)


class AuthorRead(AuthorBase):
    id: int


class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author_id: int = Field(ge=1)
    year: int = Field(ge=1400, le=2100)
    genre: str = Field(min_length=2, max_length=50)
    rating: float = Field(ge=0, le=5)
    available: bool = True


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    author_id: Optional[int] = Field(default=None, ge=1)
    year: Optional[int] = Field(default=None, ge=1400, le=2100)
    genre: Optional[str] = Field(default=None, min_length=2, max_length=50)
    rating: Optional[float] = Field(default=None, ge=0, le=5)
    available: Optional[bool] = None


class BookRead(BookBase):
    id: int


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=6, max_length=50)


class UserRead(BaseModel):
    id: int
    username: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str
