from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import Company, Service, UserRole
from app.schemas.service import ServiceCreate, ServicePublic, ServiceUpdate

router = APIRouter(prefix="/services", tags=["Services"])


@router.post("", response_model=ServicePublic, status_code=status.HTTP_201_CREATED)
def create_service(payload: ServiceCreate, current_user: CurrentUser, db: DbSession) -> Service:
    if current_user.role != UserRole.TECHNICAL_COMPANY:
        raise HTTPException(status_code=403, detail="Only technical company accounts can list services")
    company = db.get(Company, payload.company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    if company.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this company")
    service = Service(**payload.model_dump())
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.get("", response_model=list[ServicePublic])
def list_services(db: DbSession, q: str | None = None, category: str | None = None) -> list[Service]:
    query = select(Service).where(Service.is_active.is_(True))
    if q:
        query = query.where(Service.title.ilike(f"%{q}%"))
    if category:
        query = query.where(Service.category.ilike(f"%{category}%"))
    return list(db.scalars(query.order_by(Service.created_at.desc()).limit(100)))


@router.patch("/{service_id}", response_model=ServicePublic)
def update_service(service_id: int, payload: ServiceUpdate, current_user: CurrentUser, db: DbSession) -> Service:
    service = db.get(Service, service_id)
    if service is None:
        raise HTTPException(status_code=404, detail="Service not found")
    company = db.get(Company, service.company_id)
    if company is None or company.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this service")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(service_id: int, current_user: CurrentUser, db: DbSession) -> None:
    service = db.get(Service, service_id)
    if service is None:
        raise HTTPException(status_code=404, detail="Service not found")
    company = db.get(Company, service.company_id)
    if company is None or company.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this service")
    db.delete(service)
    db.commit()

