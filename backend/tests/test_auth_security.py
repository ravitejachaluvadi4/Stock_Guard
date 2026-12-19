import jwt

from app.core.config import settings
from app.modules.auth.security import (
    create_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_can_be_verified() -> None:
    password = "Correct-Horse-Battery-42"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("incorrect-password", hashed)


def test_access_token_contains_user_subject_and_role() -> None:
    token = create_access_token(subject="17", role="business_admin")

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    assert payload["sub"] == "17"
    assert payload["role"] == "business_admin"
    assert "exp" in payload
