from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

import app.db.models

from app.api.v1.router import api_router
from app.core.exceptions import AppError
from fastapi import Depends

from app.common.dependencies import get_current_user
from app.modules.auth.models import User


app = FastAPI(
    title="Delivery Management API",
    description=(
        "REST API for managing clients, recipients, "
        "parcels, couriers, zones and deliveries."
    ),
    version="1.0.0"
)


@app.exception_handler(AppError)
async def app_exception_handler(
    request: Request,
    exc: AppError
):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message}
    )


@app.get("/", tags=["Health"])
def root(
    current_user: User = Depends(get_current_user)
):
    return {
        "message": "Delivery Management API is running",
        "user": current_user.email
    }


app.include_router(
    api_router,
    prefix="/api/v1"
)