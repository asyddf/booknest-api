from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

NEW_BOOK = {"title": "Тестовая книга", "author_id": 1, "year": 2000,
            "genre": "роман", "rating": 4}


def get_token(username, password):
    response = client.post("/auth/login", data={"username": username, "password": password})
    return response.json()["access_token"]


def auth_header(username, password):
    return {"Authorization": "Bearer " + get_token(username, password)}


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "BookNest API работает"}


def test_list_books_is_public():
    response = client.get("/books")
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_filter_books_by_genre():
    response = client.get("/books", params={"genre": "фантастика"})
    assert response.status_code == 200
    assert all(book["genre"] == "фантастика" for book in response.json())


def test_book_not_found():
    response = client.get("/books/9999")
    assert response.status_code == 404


def test_login_success_returns_token():
    response = client.post("/auth/login", data={"username": "reader", "password": "reader123"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password():
    response = client.post("/auth/login", data={"username": "reader", "password": "wrong"})
    assert response.status_code == 401


def test_me_requires_token():
    assert client.get("/auth/me").status_code == 401


def test_me_returns_current_user():
    response = client.get("/auth/me", headers=auth_header("reader", "reader123"))
    assert response.status_code == 200
    assert response.json()["role"] == "member"


def test_create_book_without_token():
    assert client.post("/books", json=NEW_BOOK).status_code == 401


def test_create_book_as_member_forbidden():
    headers = auth_header("reader", "reader123")
    assert client.post("/books", json=NEW_BOOK, headers=headers).status_code == 403


def test_create_and_delete_book_as_librarian():
    headers = auth_header("librarian", "librarian123")
    created = client.post("/books", json=NEW_BOOK, headers=headers)
    assert created.status_code == 201
    book_id = created.json()["id"]
    deleted = client.delete("/books/" + str(book_id), headers=headers)
    assert deleted.status_code == 204
    assert client.get("/books/" + str(book_id)).status_code == 404


def test_invalid_rating_returns_422():
    headers = auth_header("librarian", "librarian123")
    bad_book = dict(NEW_BOOK, rating=7)
    assert client.post("/books", json=bad_book, headers=headers).status_code == 422


def test_register_duplicate_username():
    data = {"username": "testuser", "password": "secret123"}
    first = client.post("/auth/register", json=data)
    second = client.post("/auth/register", json=data)
    assert first.status_code in (201, 409)
    assert second.status_code == 409


def test_wishlist_add_and_list():
    headers = auth_header("reader", "reader123")
    client.post("/me/wishlist/2", headers=headers)
    response = client.get("/me/wishlist", headers=headers)
    assert response.status_code == 200
    assert 2 in [book["id"] for book in response.json()]


def test_cors_allows_known_origin():
    response = client.options("/books", headers={
        "Origin": "http://localhost:5500",
        "Access-Control-Request-Method": "GET",
    })
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5500"


def test_register_then_login_flow():
    name = "newreader"
    first = client.post("/auth/register", json={"username": name, "password": "secret12"})
    assert first.status_code in (201, 409)
    login = client.post("/auth/login", data={"username": name, "password": "secret12"})
    assert login.status_code == 200
    headers = {"Authorization": "Bearer " + login.json()["access_token"]}
    me = client.get("/auth/me", headers=headers)
    assert me.json()["role"] == "member"
