from collections.abc import Callable
from typing import TypeVar, Generic

from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository, ModelType
from app.core.exceptions import (
    ConflictError,
    BusinessRuleError,
    NotFoundError
)


ResultType = TypeVar("ResultType")


class BaseService(Generic[ModelType]):

    def __init__(
        self,
        db: Session,
        repository: BaseRepository
    ):
        self.db = db
        self.repository = repository

    def _execute(self, operation: Callable[[], ResultType]) -> ResultType:
        try:
            result = operation()
            self.db.commit()

            if result is not None:
                self.db.refresh(result)

            return result

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "The operation violates a database constraint"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def get(self, entity_id: int) -> ModelType:
        entity = self.repository.get_by_id(entity_id)

        if entity is None:
            raise NotFoundError(
                f"{self.repository.model.__name__} not found"
            )

        return entity

    def get_all(
        self,
        skip: int = 0,
        limit: int = 20
    ):
        return self.repository.get_all(skip, limit)

    def create(self, payload: BaseModel) -> ModelType:
        data = payload.model_dump()

        return self._execute(
            lambda: self.repository.create(data)
        )

    def update(
        self,
        entity_id: int,
        payload: BaseModel
    ) -> ModelType:

        entity = self.get(entity_id)

        data = payload.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        if not data:
            raise BusinessRuleError(
                "At least one field must be provided"
            )

        return self._execute(
            lambda: self.repository.update(entity, data)
        )

    def delete(self, entity_id: int) -> None:
        entity = self.get(entity_id)

        self._execute(
            lambda: self.repository.delete(entity)
        )