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


class CourierService(BaseService[Courier]):

    def __init__(self, db: Session):
        super().__init__(
            db,
            CourierRepository(db)
        )

        self.zones = ZoneRepository(db)

    def create(self, payload: CourierCreate) -> Courier:
        if self.zones.get_by_id(payload.zone_id) is None:
            raise NotFoundError("Delivery zone not found")

        return super().create(payload)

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