from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.parcels.repository import ParcelRepository
from app.modules.tracking.repository import TrackingRepository


class TrackingService:

    def __init__(self, db: Session):
        self.db = db
        self.parcels = ParcelRepository(db)
        self.tracking = TrackingRepository(db)

    def get_parcel_history(self, parcel_id: int):
        if self.parcels.get_by_id(parcel_id) is None:
            raise NotFoundError("Parcel not found")

        return self.tracking.get_by_parcel_id(parcel_id)

    def get_history_by_tracking_number(
        self,
        tracking_number: str
    ):
        parcel = self.parcels.get_by_tracking_number(tracking_number)

        if parcel is None:
            raise NotFoundError("Parcel not found")

        return self.tracking.get_by_parcel_id(parcel.id)