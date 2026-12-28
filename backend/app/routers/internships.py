from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import Application, Company, Internship, UserRole
from app.schemas.application import ApplicationCreate, ApplicationPublic, ApplicationStatusUpdate
from app.schemas.internship import InternshipCreate, InternshipPublic, InternshipUpdate
from app.services.notification_service import create_notification

router = APIRouter(prefix="/internships", tags=["Internships"])


def owned_internship_or_403(internship: Internship, current_user_id: int, db: DbSession) -> None:
    company = db.get(Company, internship.company_id)
    if company is None or company.owner_id != current_user_id:
        raise HTTPException(status_code=403, detail="You do not own this internship listing")


@router.post("", response_model=InternshipPublic, status_code=status.HTTP_201_CREATED)
def create_internship(payload: InternshipCreate, current_user: CurrentUser, db: DbSession) -> Internship:
    if current_user.role not in {UserRole.INDUSTRY, UserRole.TECHNICAL_COMPANY}:
        raise HTTPException(status_code=403, detail="Only company accounts can publish internships")
    company = db.get(Company, payload.company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    if company.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this company")
    internship = Internship(posted_by=current_user.id, **payload.model_dump())
    db.add(internship)
    db.commit()
    db.refresh(internship)
    return internship


@router.get("", response_model=list[InternshipPublic])
def list_internships(db: DbSession, q: str | None = None, location: str | None = None) -> list[Internship]:
    query = select(Internship).where(Internship.status == "open")
    if q:
        query = query.where(Internship.title.ilike(f"%{q}%"))
    if location:
        query = query.where(Internship.location.ilike(f"%{location}%"))
    return list(db.scalars(query.order_by(Internship.created_at.desc()).limit(100)))


@router.patch("/{internship_id}", response_model=InternshipPublic)
def update_internship(internship_id: int, payload: InternshipUpdate, current_user: CurrentUser, db: DbSession) -> Internship:
    internship = db.get(Internship, internship_id)
    if internship is None:
        raise HTTPException(status_code=404, detail="Internship not found")
    owned_internship_or_403(internship, current_user.id, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(internship, field, value)
    db.commit()
    db.refresh(internship)
    return internship


@router.post("/{internship_id}/applications", response_model=ApplicationPublic, status_code=status.HTTP_201_CREATED)
def apply_for_internship(internship_id: int, payload: ApplicationCreate, current_user: CurrentUser, db: DbSession) -> Application:
    if current_user.role not in {UserRole.STUDENT, UserRole.PROFESSIONAL}:
        raise HTTPException(status_code=403, detail="Only students and professionals can apply to internships")
    internship = db.get(Internship, internship_id)
    if internship is None or internship.status != "open":
        raise HTTPException(status_code=404, detail="Open internship not found")
    company = db.get(Company, internship.company_id)
    if company and company.owner_id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot apply to your own listing")
    existing = db.scalar(select(Application.id).where(Application.internship_id == internship_id, Application.applicant_id == current_user.id))
    if existing:
        raise HTTPException(status_code=409, detail="You already applied to this internship")
    application = Application(applicant_id=current_user.id, internship_id=internship_id, cover_message=payload.cover_message)
    db.add(application)
    create_notification(db, internship.posted_by, "New internship application", f"{current_user.full_name} applied for {internship.title}.")
    db.commit()
    db.refresh(application)
    return application


@router.get("/{internship_id}/applications", response_model=list[ApplicationPublic])
def list_internship_applications(internship_id: int, current_user: CurrentUser, db: DbSession) -> list[Application]:
    internship = db.get(Internship, internship_id)
    if internship is None:
        raise HTTPException(status_code=404, detail="Internship not found")
    owned_internship_or_403(internship, current_user.id, db)
    return list(db.scalars(select(Application).where(Application.internship_id == internship_id).order_by(Application.created_at.desc())))


@router.patch("/applications/{application_id}", response_model=ApplicationPublic)
def update_internship_application(application_id: int, payload: ApplicationStatusUpdate, current_user: CurrentUser, db: DbSession) -> Application:
    application = db.get(Application, application_id)
    if application is None or application.internship_id is None:
        raise HTTPException(status_code=404, detail="Internship application not found")
    internship = db.get(Internship, application.internship_id)
    if internship is None:
        raise HTTPException(status_code=404, detail="Internship not found")
    owned_internship_or_403(internship, current_user.id, db)
    application.status = payload.status
    create_notification(db, application.applicant_id, "Application status updated", f"Your internship application is now {payload.status.replace('_', ' ')}.")
    db.commit()
    db.refresh(application)
    return application

