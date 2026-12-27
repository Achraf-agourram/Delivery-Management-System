from datetime import datetime

from pydantic import EmailStr, Field

from app.common.schemas import BaseSchema, ORMResponse
from app.modules.auth.enums import UserRole


class RegisterRequest(BaseSchema):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: str = Field(min_length=4, max_length=30)
    address: str = Field(min_length=1, max_length=500)


class UserResponse(ORMResponse):
    id: int
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime


class TokenResponse(BaseSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int