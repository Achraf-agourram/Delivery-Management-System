from fastapi import APIRouter, Depends

from app.common.dependencies import get_current_user

from app.modules.auth.router import router as auth_router
from app.modules.public.router import router as public_router

from app.modules.clients.router import router as clients_router
from app.modules.recipients.router import router as recipients_router
from app.modules.couriers.router import router as couriers_router
from app.modules.zones.router import router as zones_router
from app.modules.parcels.router import router as parcels_router
from app.modules.tracking.router import router as tracking_router


api_router = APIRouter()

protected_router = APIRouter(
    dependencies=[Depends(get_current_user)]
)

protected_router.include_router(clients_router)
protected_router.include_router(recipients_router)
protected_router.include_router(couriers_router)
protected_router.include_router(zones_router)
protected_router.include_router(parcels_router)
protected_router.include_router(tracking_router)

api_router.include_router(auth_router)
api_router.include_router(public_router)
api_router.include_router(protected_router)