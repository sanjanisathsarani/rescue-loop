from app import app
from werkzeug.security import generate_password_hash, check_password_hash

def test_password_hashing():
    hashed = generate_password_hash("Rescue123")
    assert check_password_hash(hashed, "Rescue123") is True
    assert check_password_hash(hashed, "WrongPass") is False

def test_public_pages_load():
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/login").status_code == 200
    assert client.get("/register").status_code == 200

def test_protected_users_page_redirects_when_logged_out():
    client = app.test_client()
    res = client.get("/users")
    assert res.status_code == 302
