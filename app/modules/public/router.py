from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.modules.parcels.service import ParcelService
from app.modules.parcels.schemas import PublicParcelStatusResponse


router = APIRouter(
    prefix="/public",
    tags=["Public Tracking"]
)


def get_parcel_service(
    db: Session = Depends(get_db)
) -> ParcelService:
    return ParcelService(db)


@router.get(
    "/colis/{parcel_id}/statut",
    response_model=PublicParcelStatusResponse
)
def get_public_parcel_status(
    parcel_id: int,
    service: ParcelService = Depends(get_parcel_service)
):
    return service.get_public_status(parcel_id)