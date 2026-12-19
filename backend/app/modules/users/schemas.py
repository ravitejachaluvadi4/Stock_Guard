from pydantic import BaseModel, ConfigDict, EmailStr

from app.modules.users.models import UserRole


class UserSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
