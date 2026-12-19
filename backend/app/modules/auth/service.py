from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.security import create_access_token, verify_password
from app.modules.users.models import User


def authenticate_user(db: Session, email: str, password: str) -> tuple[str, User] | None:
    normalized_email = email.strip().lower()
    user = db.scalar(select(User).where(User.email == normalized_email))

    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None

    token = create_access_token(subject=str(user.id), role=user.role.value)
    return token, user
