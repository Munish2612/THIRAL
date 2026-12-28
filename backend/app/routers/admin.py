from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import User, UserRole
from app.schemas.user import UserAdminUpdate, UserPublic

router = APIRouter(prefix="/admin", tags=["Admin"])


def require_admin(current_user: CurrentUser) -> None:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")


@router.get("/users", response_model=list[UserPublic])
def list_users(current_user: CurrentUser, db: DbSession, role: UserRole | None = None) -> list[User]:
    require_admin(current_user)
    query = select(User)
    if role:
        query = query.where(User.role == role)
    return list(db.scalars(query.order_by(User.created_at.desc()).limit(200)))


@router.patch("/users/{user_id}", response_model=UserPublic)
def update_user(user_id: int, payload: UserAdminUpdate, current_user: CurrentUser, db: DbSession) -> User:
    require_admin(current_user)
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id and (
        payload.role not in (None, UserRole.ADMIN) or payload.is_active is False
    ):
        raise HTTPException(status_code=400, detail="You cannot demote or deactivate your own admin account")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user

