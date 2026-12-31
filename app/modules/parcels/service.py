import secrets

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError
)

from app.modules.clients.repository import ClientRepository
from app.modules.recipients.repository import RecipientRepository
from app.modules.couriers.repository import CourierRepository
from app.modules.zones.repository import ZoneRepository
from app.modules.parcels.repository import ParcelRepository
from app.modules.parcels.models import Parcel
from app.modules.parcels.enums import ParcelStatus
from app.modules.parcels.schemas import (
    ParcelCreate,
    ParcelUpdate
)
from app.modules.tracking.repository import TrackingRepository

from app.core.exceptions import ForbiddenError
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User


class ParcelService:

    ALLOWED_TRANSITIONS = {
        ParcelStatus.CREATED: {
            ParcelStatus.COLLECTED
        },
        ParcelStatus.COLLECTED: {
            ParcelStatus.IN_STORAGE
        },
        ParcelStatus.IN_STORAGE: {
            ParcelStatus.IN_TRANSIT
        },
        ParcelStatus.IN_TRANSIT: {
            ParcelStatus.IN_STORAGE,
            ParcelStatus.OUT_FOR_DELIVERY
        },
        ParcelStatus.OUT_FOR_DELIVERY: {
            ParcelStatus.IN_TRANSIT,
            ParcelStatus.DELIVERED
        },
        ParcelStatus.DELIVERED: set()
    }

    def __init__(self, db: Session):
        self.db = db

        self.parcels = ParcelRepository(db)
        self.clients = ClientRepository(db)
        self.recipients = RecipientRepository(db)
        self.couriers = CourierRepository(db)
        self.zones = ZoneRepository(db)
        self.tracking = TrackingRepository(db)

    def _get_parcel(self, parcel_id: int) -> Parcel:
        parcel = self.parcels.get_by_id(parcel_id)

        if parcel is None:
            raise NotFoundError("Parcel not found")

        return parcel

    def _generate_tracking_number(self) -> str:
        return f"DLV-{secrets.token_hex(6).upper()}"

    def create(self, payload: ParcelCreate, sender_id: int) -> Parcel:
        if self.clients.get_by_id(payload.sender_id) is None:
            raise NotFoundError("Sender not found")

        if self.recipients.get_by_id(payload.recipient_id) is None:
            raise NotFoundError("Recipient not found")

        if self.zones.get_by_id(payload.zone_id) is None:
            raise NotFoundError("Delivery zone not found")

        data = payload.model_dump()
        data["sender_id"] = sender_id

        data["tracking_number"] = self._generate_tracking_number()
        data["status"] = ParcelStatus.CREATED

        try:
            parcel = self.parcels.create(data)

            self.tracking.create({
                "parcel_id": parcel.id,
                "status": ParcelStatus.CREATED,
                "comment": "Parcel created"
            })

            self.db.commit()
            self.db.refresh(parcel)

            return parcel

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "Unable to create parcel because of a database constraint"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, parcel_id: int) -> Parcel:
        return self._get_parcel(parcel_id)

    def get_by_tracking_number(
        self,
        tracking_number: str
    ) -> Parcel:

        parcel = self.parcels.get_by_tracking_number(tracking_number)

        if parcel is None:
            raise NotFoundError("Parcel not found")

        return parcel

    def get_filtered(
        self,
        user: User,
        **filters
    ):

        if user.role == UserRole.CLIENT_EXPEDITEUR:

            if user.client is None:
                raise ForbiddenError("Client profile not found")

            filters.pop("sender_id", None)
            filters["sender_id"] = user.client.id

        elif user.role == UserRole.LIVREUR:

            if user.courier is None:
                raise ForbiddenError("Courier profile not found")

            filters.pop("courier_id", None)
            filters["courier_id"] = user.courier.id

        return self.parcels.get_filtered(**filters)

    def update(
        self,
        parcel_id: int,
        payload: ParcelUpdate
    ) -> Parcel:

        parcel = self._get_parcel(parcel_id)

        data = payload.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        if not data:
            raise BusinessRuleError(
                "At least one field must be provided"
            )

        try:
            self.parcels.update(parcel, data)

            self.db.commit()
            self.db.refresh(parcel)

            return parcel

        except Exception:
            self.db.rollback()
            raise

    def assign_courier(
        self,
        parcel_id: int,
        courier_id: int,
        user: User
    ) -> Parcel:

        if user.role != UserRole.GESTIONNAIRE:
            raise ForbiddenError(
                "Only managers can assign couriers"
            )

        parcel = self._get_parcel(parcel_id)

        courier = self.couriers.get_by_id(courier_id)

        if courier is None:
            raise NotFoundError("Courier not found")

        if courier.zone_id != parcel.zone_id:
            raise BusinessRuleError(
                "Courier does not belong to the parcel's delivery zone"
            )

        if parcel.status == ParcelStatus.DELIVERED:
            raise BusinessRuleError(
                "A delivered parcel cannot be reassigned"
            )

        try:
            self.parcels.update(
                parcel,
                {"courier_id": courier.id}
            )

            self.db.commit()
            self.db.refresh(parcel)

            return parcel

        except Exception:
            self.db.rollback()
            raise

    def update_status(
        self,
        parcel_id: int,
        new_status: ParcelStatus,
        user: User,
        comment: str | None = None
    ) -> Parcel:

        parcel = self._get_parcel(parcel_id)

        if user.role == UserRole.LIVREUR:
            if (
                user.courier is None
                or parcel.courier_id != user.courier.id
            ):
                raise ForbiddenError(
                    "You can only update parcels assigned to you"
                )

        elif user.role != UserRole.GESTIONNAIRE:
            raise ForbiddenError(
                "You cannot update parcel statuses"
            )

        allowed = self.ALLOWED_TRANSITIONS.get(parcel.status, set())

        if new_status not in allowed:
            raise BusinessRuleError(
                f"Cannot change status from {parcel.status.value} "
                f"to {new_status.value}"
            )

        if new_status in {
            ParcelStatus.COLLECTED,
            ParcelStatus.OUT_FOR_DELIVERY,
            ParcelStatus.DELIVERED
        } and parcel.courier_id is None:
            raise BusinessRuleError(
                "A courier must be assigned before this status transition"
            )

        if new_status == ParcelStatus.DELIVERED:
            if not parcel.proof_of_delivery_path:
                raise BusinessRuleError(
                    "Delivery proof is required before marking a parcel as delivered"
                )

        try:
            self.parcels.update(
                parcel,
                {"status": new_status}
            )

            self.tracking.create({
                "parcel_id": parcel.id,
                "status": new_status,
                "comment": comment
            })

            self.db.commit()
            self.db.refresh(parcel)

            return parcel

        except Exception:
            self.db.rollback()
            raise

    def set_delivery_proof(
        self,
        parcel_id: int,
        proof_path: str,
        user: User
    ) -> Parcel:

        if user.role == UserRole.LIVREUR:
            if user.courier is None or parcel.courier_id != user.courier.id:
                raise ForbiddenError(
                    "You can only upload proof for your assigned parcels"
                )

        elif user.role != UserRole.GESTIONNAIRE:
            raise ForbiddenError(
                "You cannot upload delivery proof"
            )

        parcel = self._get_parcel(parcel_id)

        if parcel.status != ParcelStatus.OUT_FOR_DELIVERY:
            raise BusinessRuleError(
                "Delivery proof can only be uploaded when the parcel is out for delivery"
            )

        if not proof_path.strip():
            raise BusinessRuleError(
                "Delivery proof path cannot be empty"
            )

        try:
            self.parcels.update(
                parcel,
                {"proof_of_delivery_path": proof_path}
            )

            self.db.commit()
            self.db.refresh(parcel)

            return parcel

        except Exception:
            self.db.rollback()
            raise

    def get_tracking_history(self, parcel_id: int):
        self._get_parcel(parcel_id)

        return self.tracking.get_by_parcel_id(parcel_id)

    def get_public_status(self, parcel_id: int):
        parcel = self._get_parcel(parcel_id)

        latest_event = self.tracking.get_latest_by_parcel_id(
            parcel.id
        )

        return {
            "status": parcel.status,
            "last_updated_at": (
                latest_event.changed_at
                if latest_event
                else parcel.created_at
            ),
            "destination_city": parcel.destination_city
        }

    def _check_parcel_access(
        self,
        parcel: Parcel,
        user: User
    ) -> None:

        if user.role == UserRole.GESTIONNAIRE:
            return

        if user.role == UserRole.CLIENT_EXPEDITEUR:
            if user.client is not None and parcel.sender_id == user.client.id:
                return

        if user.role == UserRole.LIVREUR:
            if user.courier is not None and parcel.courier_id == user.courier.id:
                return

        raise ForbiddenError(
            "You do not have access to this parcel"
        )

    def get_for_user(
        self,
        parcel_id: int,
        user: User
    ) -> Parcel:

        parcel = self._get_parcel(parcel_id)

        self._check_parcel_access(parcel, user)

        return parcel