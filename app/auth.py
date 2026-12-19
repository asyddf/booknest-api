import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

# Настройки читаются из файла .env
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "booknest-learning-secret-key-change-me-0123456789")
ALGORITHM = "HS256"
TOKEN_MINUTES = int(os.getenv("TOKEN_MINUTES", "60"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Пользователи хранятся в памяти: имя -> данные
users_db = {}
user_counter = {"id": 0}


def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password, password_hash):
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def add_user(username, password, role):
    user_counter["id"] += 1
    user = {
        "id": user_counter["id"],
        "username": username,
        "password_hash": hash_password(password),
        "role": role,
        "wishlist": [],
    }
    users_db[username] = user
    return user


def create_token(user):
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)
    payload = {"sub": user["username"], "role": user["role"], "exp": expires}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)):
    error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось проверить токен",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise error
    user = users_db.get(payload.get("sub"))
    if user is None:
        raise error
    return user


def require_librarian(user=Depends(get_current_user)):
    if user["role"] != "librarian":
        raise HTTPException(status_code=403, detail="Нужна роль librarian")
    return user


# Тестовые пользователи для проверки
add_user("librarian", "librarian123", "librarian")
add_user("reader", "reader123", "member")
