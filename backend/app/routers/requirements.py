from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import Company, Requirement, UserRole
from app.schemas.requirement import RequirementCreate, RequirementPublic, RequirementUpdate

router = APIRouter(prefix="/requirements", tags=["Requirements"])


@router.post("", response_model=RequirementPublic, status_code=status.HTTP_201_CREATED)
def create_requirement(payload: RequirementCreate, current_user: CurrentUser, db: DbSession) -> Requirement:
    if current_user.role != UserRole.INDUSTRY:
        raise HTTPException(status_code=403, detail="Only industry accounts can post requirements")
    if payload.company_id is not None:
        company = db.get(Company, payload.company_id)
        if company is None:
            raise HTTPException(status_code=404, detail="Company not found")
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="You do not own this company")
    requirement = Requirement(created_by=current_user.id, **payload.model_dump())
    db.add(requirement)
    db.commit()
    db.refresh(requirement)
    return requirement


@router.get("", response_model=list[RequirementPublic])
def list_requirements(db: DbSession, industry: str | None = None, status_filter: str = "open") -> list[Requirement]:
    query = select(Requirement)
    if status_filter in {"open", "closed"}:
        query = query.where(Requirement.status == status_filter)
    if industry:
        query = query.where(Requirement.industry.ilike(f"%{industry}%"))
    return list(db.scalars(query.order_by(Requirement.created_at.desc()).limit(100)))


@router.get("/{requirement_id}", response_model=RequirementPublic)
def get_requirement(requirement_id: int, db: DbSession) -> Requirement:
    requirement = db.get(Requirement, requirement_id)
    if requirement is None:
        raise HTTPException(status_code=404, detail="Requirement not found")
    return requirement


@router.patch("/{requirement_id}", response_model=RequirementPublic)
def update_requirement(requirement_id: int, payload: RequirementUpdate, current_user: CurrentUser, db: DbSession) -> Requirement:
    requirement = db.get(Requirement, requirement_id)
    if requirement is None:
        raise HTTPException(status_code=404, detail="Requirement not found")
    if requirement.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You do not own this requirement")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(requirement, field, value)
    db.commit()
    db.refresh(requirement)
    return requirement

