from datetime import datetime

from app.common.schemas import ORMResponse
from app.modules.parcels.enums import ParcelStatus


class TrackingEventResponse(ORMResponse):
    id: int
    parcel_id: int
    status: ParcelStatus
    changed_at: datetime
    comment: str | None