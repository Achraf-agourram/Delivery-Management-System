from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.common.pagination import PageResponse
from app.modules.recipients.service import RecipientService
from app.modules.recipients.schemas import (
    RecipientCreate,
    RecipientUpdate,
    RecipientResponse
)
from app.common.dependencies import require_roles
from app.modules.auth.enums import UserRole

router = APIRouter(
    prefix="/recipients",
    tags=["Recipients"]
)


def get_service(
    db: Session = Depends(get_db)
) -> RecipientService:
    return RecipientService(db)


@router.post(
    "",
    response_model=RecipientResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            require_roles(
                UserRole.GESTIONNAIRE,
                UserRole.CLIENT_EXPEDITEUR
            )
        )
    ]
)
def create_recipient(
    payload: RecipientCreate,
    service: RecipientService = Depends(get_service)
):
    return service.create(payload)


@router.get(
    "",
    response_model=PageResponse[RecipientResponse],
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)
def get_recipients(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(default=None, min_length=1),
    service: RecipientService = Depends(get_service)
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
    "/{recipient_id}",
    response_model=RecipientResponse,
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)
def get_recipient(
    recipient_id: int,
    service: RecipientService = Depends(get_service)
):
    return service.get(recipient_id)


@router.patch(
    "/{recipient_id}",
    response_model=RecipientResponse,
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)
def update_recipient(
    recipient_id: int,
    payload: RecipientUpdate,
    service: RecipientService = Depends(get_service)
):
    return service.update(recipient_id, payload)


@router.delete(
    "/{recipient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)
def delete_recipient(
    recipient_id: int,
    service: RecipientService = Depends(get_service)
):
    service.delete(recipient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)