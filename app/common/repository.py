from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.base import Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):

    def __init__(self, db: Session, model: type[ModelType]):
        self.db = db
        self.model = model

    def get_by_id(self, entity_id: int) -> ModelType | None:
        return self.db.get(self.model, entity_id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[list[ModelType], int]:

        statement = select(self.model)

        return self.paginate(statement, skip, limit)

    def create(self, data: dict[str, Any]) -> ModelType:
        instance = self.model(**data)

        self.db.add(instance)
        self.db.flush()

        return instance

    def update(
        self,
        instance: ModelType,
        data: dict[str, Any]
    ) -> ModelType:

        for field, value in data.items():
            setattr(instance, field, value)

        self.db.flush()

        return instance

    def delete(self, instance: ModelType) -> None:
        self.db.delete(instance)
        self.db.flush()

    def count(self) -> int:
        statement = select(func.count()).select_from(self.model)

        return self.db.scalar(statement) or 0

    def paginate(
        self,
        statement,
        skip: int = 0,
        limit: int = 20,
        order_by=None
    ) -> tuple[list[ModelType], int]:

        count_statement = select(func.count()).select_from(
            statement.order_by(None).subquery()
        )

        total = self.db.scalar(count_statement) or 0

        if order_by is None:
            order_by = self.model.id

        statement = (
            statement
            .order_by(order_by, self.model.id)
            .offset(skip)
            .limit(limit)
        )

        items = self.db.scalars(statement).all()

        return list(items), total