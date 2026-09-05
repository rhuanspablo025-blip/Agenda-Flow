import os

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://user:password@localhost/agendaflow")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("FRONTEND_URL", "https://example.test")

from app.security import create_access_token, hash_password, verify_password


def test_password_hash_is_verifiable() -> None:
    hashed_password = hash_password("correct-horse-battery-staple")

    assert verify_password("correct-horse-battery-staple", hashed_password)
    assert not verify_password("wrong-password", hashed_password)


def test_access_token_is_created() -> None:
    token = create_access_token("7afcb3ad-0ad8-4f8d-b43d-4445ce7b4b17", "a5e7a0a0-64ff-4d45-9498-0ec050debc14")

    assert isinstance(token, str)
    assert token.count(".") == 2