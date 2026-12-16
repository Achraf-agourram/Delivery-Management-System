from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )


class ORMResponse(BaseSchema):
    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid"
    )