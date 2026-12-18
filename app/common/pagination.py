from typing import Generic, TypeVar

from pydantic import BaseModel


DataType = TypeVar("DataType")


class PageResponse(BaseModel, Generic[DataType]):
    items: list[DataType]
    total: int
    skip: int
    limit: int