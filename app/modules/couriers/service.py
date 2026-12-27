from sqlalchemy.orm import Session

from app.common.service import BaseService
from app.core.exceptions import (
    BusinessRuleError,
    NotFoundError
)
from app.modules.couriers.models import Courier
from app.modules.couriers.repository import CourierRepository
from app.modules.couriers.schemas import CourierCreate, CourierUpdate
from app.modules.zones.repository import ZoneRepository

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import ConflictError
from app.core.security import hash_password

from app.modules.auth.enums import UserRole
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository

class CourierService(BaseService[Courier]):

    def __init__(self, db: Session):
        super().__init__(
            db,
            CourierRepository(db)
        )

        self.users = UserRepository(db)
        self.zones = ZoneRepository(db)

    def create(self, payload: CourierCreate) -> Courier:

        zone = self.zones.get_by_id(payload.zone_id)

        if zone is None:
            raise NotFoundError("Delivery zone not found")

        email = str(payload.email).strip().lower()

        if self.users.get_by_email(email):
            raise ConflictError("Email is already registered")

        data = payload.model_dump(
            exclude={"email", "initial_password"}
        )

        try:
            courier = self.repository.create(data)

            user = User(
                email=email,
                hashed_password=hash_password(
                    payload.initial_password
                ),
                role=UserRole.LIVREUR,
                is_active=True
            )

            self.db.add(user)
            self.db.flush()

            self.repository.update(
                courier,
                {"user_id": user.id}
            )

            self.db.commit()
            self.db.refresh(courier)

            return courier

        except IntegrityError as error:
            self.db.rollback()

            raise ConflictError(
                "Unable to create courier account"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def update(
        self,
        courier_id: int,
        payload: CourierUpdate
    ) -> Courier:

        courier = self.get(courier_id)

        data = payload.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        new_zone_id = data.get("zone_id")

        if new_zone_id is not None:
            zone = self.zones.get_by_id(new_zone_id)

            if zone is None:
                raise NotFoundError("Delivery zone not found")

            if (
                new_zone_id != courier.zone_id
                and courier.assigned_parcels
            ):
                raise BusinessRuleError(
                    "Cannot change the zone of a courier with assigned parcels"
                )

        return super().update(courier_id, payload)

    def delete(self, courier_id: int) -> None:
        courier = self.get(courier_id)

        if courier.assigned_parcels:
            raise BusinessRuleError(
                "Cannot delete a courier with associated parcels"
            )

        super().delete(courier_id)

    def search(
        self,
        keyword: str,
        zone_id: int | None = None,
        skip: int = 0,
        limit: int = 20
    ):
        return self.repository.search(keyword, zone_id, skip, limit)