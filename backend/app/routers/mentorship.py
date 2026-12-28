from fastapi import APIRouter, HTTPException, status
from sqlalchemy import String, or_, select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import MentorProfile, MentorshipRequest, User, UserRole
from app.schemas.mentor import MentorProfileCreate, MentorProfilePublic, MentorshipDecision, MentorshipRequestCreate, MentorshipRequestPublic
from app.services.notification_service import create_notification

router = APIRouter(prefix="/mentorship", tags=["Mentorship"])


@router.post("/mentors/me", response_model=MentorProfilePublic)
def upsert_mentor_profile(payload: MentorProfileCreate, current_user: CurrentUser, db: DbSession) -> MentorProfile:
    if current_user.role != UserRole.MENTOR:
        raise HTTPException(status_code=403, detail="Only mentor accounts can create a mentor profile")
    profile = db.scalar(select(MentorProfile).where(MentorProfile.user_id == current_user.id))
    if profile is None:
        profile = MentorProfile(user_id=current_user.id, **payload.model_dump())
        db.add(profile)
    else:
        for field, value in payload.model_dump().items():
            setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/mentors", response_model=list[MentorProfilePublic])
def list_mentors(db: DbSession, q: str | None = None) -> list[MentorProfile]:
    query = select(MentorProfile)
    if q:
        query = query.where(MentorProfile.expertise.cast(String).ilike(f"%{q}%"))
    return list(db.scalars(query.order_by(MentorProfile.created_at.desc()).limit(100)))


@router.post("/requests", response_model=MentorshipRequestPublic, status_code=status.HTTP_201_CREATED)
def request_mentorship(payload: MentorshipRequestCreate, current_user: CurrentUser, db: DbSession) -> MentorshipRequest:
    if current_user.role not in {UserRole.STUDENT, UserRole.PROFESSIONAL}:
        raise HTTPException(status_code=403, detail="Only students and professionals can request mentorship")
    profile = db.scalar(select(MentorProfile).where(MentorProfile.user_id == payload.mentor_id))
    if profile is None or payload.mentor_id == current_user.id:
        raise HTTPException(status_code=404, detail="Mentor not found")
    request = MentorshipRequest(requester_id=current_user.id, mentor_id=payload.mentor_id, message=payload.message)
    db.add(request)
    create_notification(db, payload.mentor_id, "New mentorship request", f"{current_user.full_name} requested mentorship.")
    db.commit()
    db.refresh(request)
    return request


@router.get("/requests", response_model=list[MentorshipRequestPublic])
def list_mentorship_requests(current_user: CurrentUser, db: DbSession) -> list[MentorshipRequest]:
    query = select(MentorshipRequest).where(or_(MentorshipRequest.requester_id == current_user.id, MentorshipRequest.mentor_id == current_user.id))
    return list(db.scalars(query.order_by(MentorshipRequest.created_at.desc()).limit(100)))


@router.patch("/requests/{request_id}", response_model=MentorshipRequestPublic)
def decide_mentorship_request(request_id: int, payload: MentorshipDecision, current_user: CurrentUser, db: DbSession) -> MentorshipRequest:
    request = db.get(MentorshipRequest, request_id)
    if request is None:
        raise HTTPException(status_code=404, detail="Mentorship request not found")
    if request.mentor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the requested mentor can decide")
    if request.status != "pending":
        raise HTTPException(status_code=409, detail="This request has already been decided")
    request.status = payload.status
    create_notification(db, request.requester_id, "Mentorship request updated", f"Your request was {payload.status}.")
    db.commit()
    db.refresh(request)
    return request


