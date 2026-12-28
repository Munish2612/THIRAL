from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import Application, Company, Job, UserRole
from app.schemas.application import ApplicationCreate, ApplicationPublic, ApplicationStatusUpdate
from app.schemas.job import JobCreate, JobPublic, JobUpdate
from app.services.notification_service import create_notification

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def owned_job_or_403(job: Job, current_user_id: int, db: DbSession) -> None:
    company = db.get(Company, job.company_id)
    if company is None or company.owner_id != current_user_id:
        raise HTTPException(status_code=403, detail="You do not own this job listing")


@router.post("", response_model=JobPublic, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate, current_user: CurrentUser, db: DbSession) -> Job:
    if current_user.role not in {UserRole.INDUSTRY, UserRole.TECHNICAL_COMPANY}:
        raise HTTPException(status_code=403, detail="Only company accounts can publish jobs")
    company = db.get(Company, payload.company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    if company.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this company")
    job = Job(posted_by=current_user.id, **payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("", response_model=list[JobPublic])
def list_jobs(db: DbSession, q: str | None = None, location: str | None = None) -> list[Job]:
    query = select(Job).where(Job.status == "open")
    if q:
        query = query.where(Job.title.ilike(f"%{q}%"))
    if location:
        query = query.where(Job.location.ilike(f"%{location}%"))
    return list(db.scalars(query.order_by(Job.created_at.desc()).limit(100)))


@router.get("/{job_id}", response_model=JobPublic)
def get_job(job_id: int, db: DbSession) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.patch("/{job_id}", response_model=JobPublic)
def update_job(job_id: int, payload: JobUpdate, current_user: CurrentUser, db: DbSession) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    owned_job_or_403(job, current_user.id, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(job, field, value)
    db.commit()
    db.refresh(job)
    return job


@router.post("/{job_id}/applications", response_model=ApplicationPublic, status_code=status.HTTP_201_CREATED)
def apply_for_job(job_id: int, payload: ApplicationCreate, current_user: CurrentUser, db: DbSession) -> Application:
    if current_user.role not in {UserRole.STUDENT, UserRole.PROFESSIONAL}:
        raise HTTPException(status_code=403, detail="Only students and professionals can apply to jobs")
    job = db.get(Job, job_id)
    if job is None or job.status != "open":
        raise HTTPException(status_code=404, detail="Open job not found")
    company = db.get(Company, job.company_id)
    if company and company.owner_id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot apply to your own listing")
    existing = db.scalar(select(Application.id).where(Application.job_id == job_id, Application.applicant_id == current_user.id))
    if existing:
        raise HTTPException(status_code=409, detail="You already applied to this job")
    application = Application(applicant_id=current_user.id, job_id=job_id, cover_message=payload.cover_message)
    db.add(application)
    create_notification(db, job.posted_by, "New job application", f"{current_user.full_name} applied for {job.title}.")
    db.commit()
    db.refresh(application)
    return application


@router.get("/applications/me", response_model=list[ApplicationPublic])
def my_job_applications(current_user: CurrentUser, db: DbSession) -> list[Application]:
    return list(db.scalars(select(Application).where(Application.applicant_id == current_user.id, Application.job_id.is_not(None)).order_by(Application.created_at.desc())))


@router.get("/{job_id}/applications", response_model=list[ApplicationPublic])
def list_job_applications(job_id: int, current_user: CurrentUser, db: DbSession) -> list[Application]:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    owned_job_or_403(job, current_user.id, db)
    return list(db.scalars(select(Application).where(Application.job_id == job_id).order_by(Application.created_at.desc())))


@router.patch("/applications/{application_id}", response_model=ApplicationPublic)
def update_application(application_id: int, payload: ApplicationStatusUpdate, current_user: CurrentUser, db: DbSession) -> Application:
    application = db.get(Application, application_id)
    if application is None or application.job_id is None:
        raise HTTPException(status_code=404, detail="Job application not found")
    job = db.get(Job, application.job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    owned_job_or_403(job, current_user.id, db)
    application.status = payload.status
    create_notification(db, application.applicant_id, "Application status updated", f"Your application for {job.title} is now {payload.status.replace('_', ' ')}.")
    db.commit()
    db.refresh(application)
    return application

