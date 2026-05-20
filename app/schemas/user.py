from datetime import datetime

from pydantic import EmailStr

from app.models.user import UserRole
from app.schemas.base import APIModel


class UserRead(APIModel):
    id: int
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime


class UserRoleUpdate(APIModel):
    role: UserRole


class UserActiveUpdate(APIModel):
    is_active: bool
