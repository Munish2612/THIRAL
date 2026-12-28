from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import Company, UserRole
from app.schemas.company import CompanyCreate, CompanyPublic, CompanyUpdate

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.post("", response_model=CompanyPublic, status_code=status.HTTP_201_CREATED)
def create_company(payload: CompanyCreate, current_user: CurrentUser, db: DbSession) -> Company:
    if current_user.role not in {UserRole.INDUSTRY, UserRole.TECHNICAL_COMPANY}:
        raise HTTPException(status_code=403, detail="Only industry or technical company accounts can create a company")
    if db.scalar(select(Company.id).where(Company.owner_id == current_user.id)):
        raise HTTPException(status_code=409, detail="This account already owns a company")
    company = Company(owner_id=current_user.id, **payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@router.get("", response_model=list[CompanyPublic])
def list_companies(db: DbSession, q: str | None = None, industry: str | None = None) -> list[Company]:
    query = select(Company)
    if q:
        query = query.where(Company.name.ilike(f"%{q}%"))
    if industry:
        query = query.where(Company.industry.ilike(f"%{industry}%"))
    return list(db.scalars(query.order_by(Company.name).limit(100)))


@router.get("/me", response_model=CompanyPublic)
def get_my_company(current_user: CurrentUser, db: DbSession) -> Company:
    company = db.scalar(select(Company).where(Company.owner_id == current_user.id))
    if company is None:
        raise HTTPException(status_code=404, detail="Company profile not found")
    return company


@router.patch("/me", response_model=CompanyPublic)
def update_my_company(payload: CompanyUpdate, current_user: CurrentUser, db: DbSession) -> Company:
    company = db.scalar(select(Company).where(Company.owner_id == current_user.id))
    if company is None:
        raise HTTPException(status_code=404, detail="Company profile not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(company, field, value)
    db.commit()
    db.refresh(company)
    return company


@router.get("/{company_id}", response_model=CompanyPublic)
def get_company(company_id: int, db: DbSession) -> Company:
    company = db.get(Company, company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return company

