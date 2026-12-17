from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError
import app.db.models


app = FastAPI(
    title="Delivery Management API",
    description="API for managing clients, parcels, couriers and deliveries.",
    version="1.0.0"
)


@app.exception_handler(AppError)
async def app_exception_handler(
    request: Request,
    exc: AppError
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message
        }
    )