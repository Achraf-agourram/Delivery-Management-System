from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.modules.couriers.models import Courier


class CourierRepository(BaseRepository[Courier]):

    def __init__(self, db: Session):
        super().__init__(db, Courier)

    def search(
        self,
        keyword: str,
        zone_id: int | None = None,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[list[Courier], int]:

        pattern = f"%{keyword.strip()}%"

        statement = select(Courier).where(
            or_(
                Courier.first_name.ilike(pattern),
                Courier.last_name.ilike(pattern),
                Courier.phone.ilike(pattern),
                Courier.vehicle.ilike(pattern)
            )
        )

        if zone_id is not None:
            statement = statement.where(Courier.zone_id == zone_id)

        return self.paginate(
            statement,
            skip,
            limit,
            order_by=Courier.last_name
        )