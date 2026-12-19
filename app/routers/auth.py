from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app import auth
from app.schemas import RegisterIn, Token, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn):
    if data.username in auth.users_db:
        raise HTTPException(status_code=409, detail="Имя уже занято")
    # Через регистрацию всегда создаётся роль member
    return auth.add_user(data.username, data.password, "member")


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = auth.users_db.get(form.username)
    if user is None or not auth.verify_password(form.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверное имя или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": auth.create_token(user), "token_type": "bearer"}


@router.get("/me", response_model=UserRead)
def me(user=Depends(auth.get_current_user)):
    return user
