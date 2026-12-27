from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.common.pagination import PageResponse
from app.modules.clients.service import ClientService
from app.modules.clients.schemas import (
    ClientCreate,
    ClientUpdate,
    ClientResponse
)

from app.common.dependencies import require_roles
from app.modules.auth.enums import UserRole

router = APIRouter(
    prefix="/clients",
    tags=["Clients"],
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)


def get_service(db: Session = Depends(get_db)) -> ClientService:
    return ClientService(db)


@router.post(
    "",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED
)
def create_client(
    payload: ClientCreate,
    service: ClientService = Depends(get_service)
):
    return service.create(payload)


@router.get(
    "",
    response_model=PageResponse[ClientResponse]
)
def get_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(default=None, min_length=1),
    service: ClientService = Depends(get_service)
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
    "/{client_id}",
    response_model=ClientResponse
)
def get_client(
    client_id: int,
    service: ClientService = Depends(get_service)
):
    return service.get(client_id)


@router.patch(
    "/{client_id}",
    response_model=ClientResponse
)
def update_client(
    client_id: int,
    payload: ClientUpdate,
    service: ClientService = Depends(get_service)
):
    return service.update(client_id, payload)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_client(
    client_id: int,
    service: ClientService = Depends(get_service)
):
    service.delete(client_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)