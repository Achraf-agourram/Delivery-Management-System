from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.parcels.repository import ParcelRepository
from app.modules.tracking.repository import TrackingRepository

from app.core.exceptions import ForbiddenError
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User


class TrackingService:

    def __init__(self, db: Session):
        self.db = db
        self.parcels = ParcelRepository(db)
        self.tracking = TrackingRepository(db)

    def get_parcel_history(
        self,
        parcel_id: int,
        user: User
    ):
        parcel = self.parcels.get_by_id(parcel_id)

        if parcel is None:
            raise NotFoundError("Parcel not found")

        self._check_access(parcel, user)

        return self.tracking.get_by_parcel_id(parcel_id)


    def get_history_by_tracking_number(
        self,
        tracking_number: str,
        user: User
    ):
        parcel = self.parcels.get_by_tracking_number(tracking_number)

        if parcel is None:
            raise NotFoundError("Parcel not found")

        self._check_access(parcel, user)

        return self.tracking.get_by_parcel_id(parcel.id)

    def get_history_by_tracking_number(
        self,
        tracking_number: str
    ):
        parcel = self.parcels.get_by_tracking_number(tracking_number)

        if parcel is None:
            raise NotFoundError("Parcel not found")

        return self.tracking.get_by_parcel_id(parcel.id)

    def _check_access(self, parcel, user: User) -> None:

        if user.role == UserRole.GESTIONNAIRE:
            return

        if (
            user.role == UserRole.CLIENT_EXPEDITEUR
            and user.client is not None
            and parcel.sender_id == user.client.id
        ):
            return

        if (
            user.role == UserRole.LIVREUR
            and user.courier is not None
            and parcel.courier_id == user.courier.id
        ):
            return

        raise ForbiddenError("You cannot access this tracking history")