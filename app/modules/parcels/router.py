from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
    status
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.common.pagination import PageResponse
from app.modules.parcels.service import ParcelService
from app.modules.parcels.enums import ParcelStatus, ParcelPriority
from app.modules.parcels.schemas import (
    ParcelCreate,
    ParcelUpdate,
    ParcelAssignCourier,
    ParcelStatusUpdate,
    ParcelResponse
)
from app.common.dependencies import require_roles
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User


router = APIRouter(
    prefix="/parcels",
    tags=["Parcels"]
)


MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_FILE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "application/pdf": ".pdf"
}


def get_service(db: Session = Depends(get_db)) -> ParcelService:
    return ParcelService(db)


@router.post(
    "",
    response_model=ParcelResponse,
    status_code=status.HTTP_201_CREATED
)
def create_parcel(
    payload: ParcelCreate,
    sender_id: int | None = Query(default=None, gt=0),
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.CLIENT_EXPEDITEUR
        )
    ),
    service: ParcelService = Depends(get_service)
):

    if current_user.role == UserRole.CLIENT_EXPEDITEUR:

        if current_user.client is None:
            raise HTTPException(
                status_code=403,
                detail="Client profile not found"
            )

        sender_id = current_user.client.id

    elif sender_id is None:
        raise HTTPException(
            status_code=422,
            detail="Managers must specify a sender_id"
        )

    return service.create(payload, sender_id)


@router.get(
    "",
    response_model=PageResponse[ParcelResponse],
    
)
def get_parcels(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
    status_filter: ParcelStatus | None = Query(default=None, alias="status"),
    zone_id: int | None = Query(default=None, gt=0),
    destination_city: str | None = None,
    priority: ParcelPriority | None = None,
    sort_by: Literal[
        "created_at",
        "tracking_number",
        "weight",
        "status",
        "destination_city",
        "priority"
    ] = "created_at",
    sort_order: Literal["asc", "desc"] = "desc",
    service: ParcelService = Depends(get_service),
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR,
            UserRole.CLIENT_EXPEDITEUR
        )
    )
):
    items, total = service.get_filtered(
        user=current_user,
        keyword=keyword,
        status=status_filter,
        zone_id=zone_id,
        destination_city=destination_city,
        priority=priority,
        sort_by=sort_by,
        sort_order=sort_order,
        skip=skip,
        limit=limit
    )

    return PageResponse(
        items=items,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get(
    "/by-tracking/{tracking_number}",
    response_model=ParcelResponse
)
def get_parcel_by_tracking_number(
    tracking_number: str,
    service: ParcelService = Depends(get_service),
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR,
            UserRole.CLIENT_EXPEDITEUR
        )
    )
):
    return service.get_by_tracking_number(tracking_number)


@router.get(
    "/{parcel_id}",
    response_model=ParcelResponse
)
def get_parcel(
    parcel_id: int,
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR,
            UserRole.CLIENT_EXPEDITEUR
        )
    ),
    service: ParcelService = Depends(get_service)
):
    return service.get_for_user(parcel_id, current_user)


@router.patch(
    "/{parcel_id}",
    response_model=ParcelResponse,
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)
def update_parcel(
    parcel_id: int,
    payload: ParcelUpdate,
    service: ParcelService = Depends(get_service)
):
    return service.update(parcel_id, payload)


@router.patch(
    "/{parcel_id}/assign-courier",
    response_model=ParcelResponse,
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ]
)
def assign_courier(
    parcel_id: int,
    payload: ParcelAssignCourier,
    current_user: User = Depends(
        require_roles(UserRole.GESTIONNAIRE)
    ),
    service: ParcelService = Depends(get_service)
):
    return service.assign_courier(
        parcel_id,
        payload.courier_id,
        current_user
    )


@router.patch(
    "/{parcel_id}/status",
    response_model=ParcelResponse,
    dependencies=[
        Depends(
            require_roles(
                UserRole.GESTIONNAIRE,
                UserRole.LIVREUR
            )
        )
    ]
)
def update_parcel_status(
    parcel_id: int,
    payload: ParcelStatusUpdate,
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR
        )
    ),
    service: ParcelService = Depends(get_service)
):
    return service.update_status(
        parcel_id,
        payload.status,
        current_user,
        payload.comment
    )


@router.post(
    "/{parcel_id}/proof",
    response_model=ParcelResponse
)
async def upload_delivery_proof(
    parcel_id: int,
    file: UploadFile = File(...),
    service: ParcelService = Depends(get_service),
    current_user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR
        )
    )
):
    parcel = service.get_by_id(parcel_id)

    if parcel.proof_of_delivery_path:
        raise HTTPException(
            status_code=409,
            detail="Delivery proof has already been uploaded"
        )

    extension = ALLOWED_FILE_TYPES.get(file.content_type)

    if extension is None:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG and PDF files are allowed"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB"
        )

    storage_directory = Path("storage/delivery_proofs")
    storage_directory.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4().hex}{extension}"
    file_path = storage_directory / filename

    file_path.write_bytes(content)

    try:
        return service.set_delivery_proof(
            parcel_id,
            str(file_path),
            current_user
        )
    except Exception:
        file_path.unlink(missing_ok=True)
        raise