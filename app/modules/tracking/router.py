from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.tracking.service import TrackingService
from app.modules.tracking.schemas import TrackingEventResponse

from app.common.dependencies import require_roles
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User


router = APIRouter(
    prefix="/tracking",
    tags=["Tracking"]
)


def get_service(
    db: Session = Depends(get_db)
) -> TrackingService:
    return TrackingService(db)


@router.get(
    "/{tracking_number}",
    response_model=list[TrackingEventResponse]
)
def get_tracking_history(
    tracking_number: str,
    service: TrackingService = Depends(get_service),
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR,
            UserRole.CLIENT_EXPEDITEUR
        )
    )
):
    return service.get_history_by_tracking_number(tracking_number)


@router.get(
    "/parcel/{parcel_id}",
    response_model=list[TrackingEventResponse]
)
def get_tracking_history_by_parcel(
    parcel_id: int,
    service: TrackingService = Depends(get_service),
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR,
            UserRole.CLIENT_EXPEDITEUR
        )
    )
):
    return service.get_parcel_history(parcel_id, current_user)