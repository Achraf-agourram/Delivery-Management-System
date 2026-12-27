from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.common.pagination import PageResponse
from app.modules.zones.service import ZoneService
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)
from app.common.dependencies import require_roles
from app.modules.auth.enums import UserRole

router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)


def get_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(db)


@router.post(
    "",
    response_model=ZoneResponse,
    status_code=status.HTTP_201_CREATED
)
def create_zone(
    payload: ZoneCreate,
    service: ZoneService = Depends(get_service)
):
    return service.create(payload)


@router.get(
    "",
    response_model=PageResponse[ZoneResponse]
)
def get_zones(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(default=None, min_length=1),
    service: ZoneService = Depends(get_service)
):
    if keyword:
        items, total = service.search(keyword, skip, limit)
    else:
        items, total = service.get_all(skip, limit)

    return PageResponse(
        items=items,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get(
    "/{zone_id}",
    response_model=ZoneResponse
)
def get_zone(
    zone_id: int,
    service: ZoneService = Depends(get_service)
):
    return service.get(zone_id)


@router.patch(
    "/{zone_id}",
    response_model=ZoneResponse
)
def update_zone(
    zone_id: int,
    payload: ZoneUpdate,
    service: ZoneService = Depends(get_service)
):
    return service.update(zone_id, payload)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_zone(
    zone_id: int,
    service: ZoneService = Depends(get_service)
):
    service.delete(zone_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)