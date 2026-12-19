import pytest
from pydantic import ValidationError

from app.modules.users.models import UserRole
from app.modules.users.schemas import UserCreate


def test_user_schema_defaults_to_warehouse_staff() -> None:
    user = UserCreate(
        full_name="Warehouse Operator",
        email="operator@example.com",
        password="safe-password-123",
    )
    assert user.role == UserRole.WAREHOUSE_STAFF


def test_user_schema_rejects_short_password() -> None:
    with pytest.raises(ValidationError):
        UserCreate(
            full_name="Warehouse Operator",
            email="operator@example.com",
            password="short",
        )
