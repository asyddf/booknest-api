import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routers import auth, authors, books, wishlist

load_dotenv()

app = FastAPI(
    title="BookNest API",
    version="2.0.0",
    description="Учебный REST API книжного клуба: книги, авторы и авторизация",
)

# CORS: адреса, с которых клиенту разрешено обращаться к API
origins = os.getenv("CORS_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(authors.router)
app.include_router(books.router)
app.include_router(wishlist.router)


@app.get("/")
def root():
    return {"message": "BookNest API работает"}


# Клиент на React отдаётся этим же сервером по адресу /client/
client_dir = os.path.join(os.path.dirname(__file__), "..", "client")
app.mount("/client", StaticFiles(directory=client_dir, html=True), name="client")
