from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import Requirement, Service, UserRole
from app.schemas.matching import MatchRecommendation
from app.services.matching_service import recommend_services

router = APIRouter(prefix="/matching", tags=["Matching"])


@router.get("/recommendations", response_model=list[MatchRecommendation])
def get_recommendations(requirement_id: int, current_user: CurrentUser, db: DbSession, limit: int = Query(default=20, ge=1, le=100)) -> list[MatchRecommendation]:
    requirement = db.get(Requirement, requirement_id)
    if requirement is None:
        raise HTTPException(status_code=404, detail="Requirement not found")
    if requirement.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You cannot view matches for this requirement")
    services = list(db.scalars(select(Service).where(Service.is_active.is_(True))))
    return recommend_services(requirement, services, limit)

