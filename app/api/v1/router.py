from fastapi import APIRouter

from app.modules.clients.router import router as clients_router
from app.modules.recipients.router import router as recipients_router
from app.modules.couriers.router import router as couriers_router
from app.modules.zones.router import router as zones_router
from app.modules.parcels.router import router as parcels_router
from app.modules.tracking.router import router as tracking_router


api_router = APIRouter()

api_router.include_router(clients_router)
api_router.include_router(recipients_router)
api_router.include_router(couriers_router)
api_router.include_router(zones_router)
api_router.include_router(parcels_router)
api_router.include_router(tracking_router)