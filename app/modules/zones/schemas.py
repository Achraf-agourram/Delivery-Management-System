from pydantic import Field

from app.common.schemas import BaseSchema, ORMResponse


class ZoneCreate(BaseSchema):
    name: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=1, max_length=20)


class ZoneUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    postal_code: str | None = Field(default=None, min_length=1, max_length=20)


class ZoneResponse(ORMResponse):
    id: int
    name: str
    postal_code: str