from getpass import getpass

from sqlalchemy import select

from app.db.session import SessionLocal
from app.modules.auth.security import hash_password
from app.modules.users.models import User, UserRole


def main() -> None:
    print("Create the first StockGuard business administrator")
    full_name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()
    password = getpass("Password (minimum 8 characters): ")
    confirm_password = getpass("Confirm password: ")

    if not full_name or not email:
        raise SystemExit("Name and email are required.")
    if len(password) < 8:
        raise SystemExit("Password must contain at least 8 characters.")
    if password != confirm_password:
        raise SystemExit("Passwords do not match.")

    with SessionLocal() as db:
        existing_user = db.scalar(select(User).where(User.email == email))
        if existing_user is not None:
            raise SystemExit("A user with this email already exists.")

        admin = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.BUSINESS_ADMIN,
            is_active=True,
        )
        db.add(admin)
        db.commit()

    print(f"Business administrator created: {email}")


if __name__ == "__main__":
    main()
