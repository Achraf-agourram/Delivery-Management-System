from pydantic import Field

from app.common.schemas import BaseSchema, ORMResponse
from pydantic import EmailStr


class CourierCreate(BaseSchema):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=4, max_length=30)
    vehicle: str = Field(min_length=1, max_length=100)
    zone_id: int = Field(gt=0)
    email: EmailStr
    initial_password: str = Field(min_length=8, max_length=128)


class CourierUpdate(BaseSchema):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, min_length=4, max_length=30)
    vehicle: str | None = Field(default=None, min_length=1, max_length=100)
    zone_id: int | None = Field(default=None, gt=0)


class CourierResponse(ORMResponse):
    id: int
    first_name: str
    last_name: str
    phone: str
    vehicle: str
    zone_id: int