from sqlalchemy.orm import Session

from app.common.service import BaseService
from app.core.exceptions import BusinessRuleError
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository


class ZoneService(BaseService[Zone]):

    def __init__(self, db: Session):
        super().__init__(
            db,
            ZoneRepository(db)
        )

    def delete(self, zone_id: int) -> None:
        zone = self.get(zone_id)

        if zone.couriers or zone.parcels:
            raise BusinessRuleError(
                "Cannot delete a zone associated with couriers or parcels"
            )

        super().delete(zone_id)

    def search(self, keyword: str, skip: int = 0, limit: int = 20):
        return self.repository.search(keyword, skip, limit)