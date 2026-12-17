from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.modules.tracking.models import TrackingEvent


class TrackingRepository(BaseRepository[TrackingEvent]):

    def __init__(self, db: Session):
        super().__init__(db, TrackingEvent)

    def get_by_parcel_id(
        self,
        parcel_id: int
    ) -> list[TrackingEvent]:

        statement = (
            select(TrackingEvent)
            .where(TrackingEvent.parcel_id == parcel_id)
            .order_by(
                TrackingEvent.changed_at.asc(),
                TrackingEvent.id.asc()
            )
        )

        return list(self.db.scalars(statement).all())

    def get_latest_by_parcel_id(
        self,
        parcel_id: int
    ) -> TrackingEvent | None:

        statement = (
            select(TrackingEvent)
            .where(TrackingEvent.parcel_id == parcel_id)
            .order_by(
                TrackingEvent.changed_at.desc(),
                TrackingEvent.id.desc()
            )
            .limit(1)
        )

        return self.db.scalars(statement).first()