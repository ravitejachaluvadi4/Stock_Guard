from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.permissions import require_roles
from app.modules.users import service
from app.modules.users.models import User, UserRole
from app.modules.users.schemas import UserCreate, UserSummary

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=list[UserSummary])
def get_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN)),
) -> list[UserSummary]:
    return [UserSummary.model_validate(user) for user in service.list_users(db)]


@router.post("", response_model=UserSummary, status_code=status.HTTP_201_CREATED)
def add_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN)),
) -> UserSummary:
    try:
        user = service.create_user(db, payload)
        return UserSummary.model_validate(user)
    except service.UserConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
