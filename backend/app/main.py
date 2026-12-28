from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import models  # noqa: F401
from app.config import settings
from app.database import Base, engine
from app.routers import admin, auth, companies, connections, internships, jobs, matching, mentorship, notifications, requirements, services, users


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.environment == "development":
        Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )


@app.get("/health", tags=["Health"])
def health() -> dict[str, str]:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    return {"status": "ok", "service": "THIRAL API", "database": "ok"}


for module_router in (
    auth.router,
    users.router,
    companies.router,
    services.router,
    requirements.router,
    connections.router,
    jobs.router,
    internships.router,
    mentorship.router,
    matching.router,
    notifications.router,
    admin.router,
):
    app.include_router(module_router, prefix="/api/v1")
