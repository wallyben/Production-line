import pytest

from src.core.security import create_token, decode_token, hash_password, verify_password


def test_password_hash_and_verify():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed)
    assert not verify_password("wrong", hashed)


def test_token_roundtrip():
    token = create_token("user-123")
    payload = decode_token(token)
    assert payload["sub"] == "user-123"


def test_invalid_token_raises():
    with pytest.raises(ValueError):
        decode_token("not.a.valid.token")
