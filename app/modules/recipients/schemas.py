from pydantic import EmailStr, Field

from app.common.schemas import BaseSchema, ORMResponse


class RecipientCreate(BaseSchema):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=4, max_length=30)
    address: str = Field(min_length=1, max_length=500)


class RecipientUpdate(BaseSchema):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=4, max_length=30)
    address: str | None = Field(default=None, min_length=1, max_length=500)


class RecipientResponse(ORMResponse):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    address: str