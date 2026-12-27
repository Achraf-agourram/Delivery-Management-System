from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.common.pagination import PageResponse
from app.modules.couriers.service import CourierService
from app.modules.couriers.schemas import (
    CourierCreate,
    CourierUpdate,
    CourierResponse
)
from app.common.dependencies import require_roles
from app.modules.auth.enums import UserRole


router = APIRouter(
    prefix="/couriers",
    tags=["Couriers"],
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)


def get_service(
    db: Session = Depends(get_db)
) -> CourierService:
    return CourierService(db)


@router.post(
    "",
    response_model=CourierResponse,
    status_code=status.HTTP_201_CREATED
)
def create_courier(
    payload: CourierCreate,
    service: CourierService = Depends(get_service)
):
    return service.create(payload)


@router.get(
    "",
    response_model=PageResponse[CourierResponse]
)
def get_couriers(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(default=None, min_length=1),
    zone_id: int | None = Query(default=None, gt=0),
    service: CourierService = Depends(get_service)
):
    if keyword or zone_id is not None:
        items, total = service.search(
            keyword or "",
            zone_id,
            skip,
            limit
        )
    else:
        items, total = service.get_all(skip, limit)

    return PageResponse(
        items=items,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get(
    "/{courier_id}",
    response_model=CourierResponse
)
def get_courier(
    courier_id: int,
    service: CourierService = Depends(get_service)
):
    return service.get(courier_id)


@router.patch(
    "/{courier_id}",
    response_model=CourierResponse
)
def update_courier(
    courier_id: int,
    payload: CourierUpdate,
    service: CourierService = Depends(get_service)
):
    return service.update(courier_id, payload)


@router.delete(
    "/{courier_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_courier(
    courier_id: int,
    service: CourierService = Depends(get_service)
):
    service.delete(courier_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)