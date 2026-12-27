from datetime import datetime
from decimal import Decimal

from pydantic import Field
from pydantic import BaseModel

from app.common.schemas import BaseSchema, ORMResponse
from app.modules.parcels.enums import ParcelStatus, ParcelPriority


class ParcelCreate(BaseSchema):
    description: str = Field(min_length=1)
    weight: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    priority: ParcelPriority = ParcelPriority.MEDIUM
    destination_city: str = Field(min_length=1, max_length=100)

    sender_id: int = Field(gt=0)
    recipient_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)


class ParcelUpdate(BaseSchema):
    description: str | None = Field(default=None, min_length=1)
    weight: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2
    )
    priority: ParcelPriority | None = None
    destination_city: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )


class ParcelAssignCourier(BaseSchema):
    courier_id: int = Field(gt=0)


class ParcelStatusUpdate(BaseSchema):
    status: ParcelStatus
    comment: str | None = None


class ParcelResponse(ORMResponse):
    id: int
    tracking_number: str
    description: str
    weight: Decimal
    status: ParcelStatus
    priority: ParcelPriority
    destination_city: str
    proof_of_delivery_path: str | None
    created_at: datetime

    sender_id: int
    recipient_id: int
    courier_id: int | None
    zone_id: int

class PublicParcelStatusResponse(BaseModel):
    status: ParcelStatus
    last_updated_at: datetime
    destination_city: str