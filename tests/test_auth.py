from werkzeug.security import generate_password_hash, check_password_hash

def test_password_hashing():
    raw = "SecurePass123"
    hashed = generate_password_hash(raw)
    assert hashed != raw
    assert check_password_hash(hashed, raw) is True
    assert check_password_hash(hashed, "WrongPass") is False
