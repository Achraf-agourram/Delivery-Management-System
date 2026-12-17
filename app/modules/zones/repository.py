from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.modules.zones.models import Zone


class ZoneRepository(BaseRepository[Zone]):

    def __init__(self, db: Session):
        super().__init__(db, Zone)

    def search(
        self,
        keyword: str,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[list[Zone], int]:

        pattern = f"%{keyword.strip()}%"

        statement = select(Zone).where(
            or_(
                Zone.name.ilike(pattern),
                Zone.postal_code.ilike(pattern)
            )
        )

        return self.paginate(
            statement,
            skip,
            limit,
            order_by=Zone.name
        )