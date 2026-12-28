from fastapi import APIRouter, HTTPException, status
from sqlalchemy import or_, select

from app.dependencies.auth import CurrentUser, DbSession
from app.models import Company, Connection, Requirement, Service, User
from app.schemas.connection import ConnectionCreate, ConnectionDecision, ConnectionPublic
from app.services.notification_service import create_notification

router = APIRouter(prefix="/connections", tags=["Connections"])


@router.post("", response_model=ConnectionPublic, status_code=status.HTTP_201_CREATED)
def send_connection(payload: ConnectionCreate, current_user: CurrentUser, db: DbSession) -> Connection:
    if payload.recipient_id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot connect to yourself")
    if payload.requirement_id is None and payload.service_id is None:
        raise HTTPException(status_code=422, detail="A requirement_id or service_id is required")
    recipient = db.get(User, payload.recipient_id)
    if recipient is None or not recipient.is_active:
        raise HTTPException(status_code=404, detail="Recipient not found")
    if payload.requirement_id is not None:
        requirement = db.get(Requirement, payload.requirement_id)
        if requirement is None:
            raise HTTPException(status_code=404, detail="Requirement not found")
        requirement_owner = current_user.id if payload.service_id is not None else payload.recipient_id
        if requirement.created_by != requirement_owner:
            raise HTTPException(status_code=422, detail="The requirement is not owned by the expected account")
    if payload.service_id is not None:
        service = db.get(Service, payload.service_id)
        company = db.get(Company, service.company_id) if service else None
        if service is None or company is None or not service.is_active:
            raise HTTPException(status_code=404, detail="Service not found")
        if company.owner_id != payload.recipient_id:
            raise HTTPException(status_code=422, detail="Recipient does not own this service")
    connection = Connection(sender_id=current_user.id, **payload.model_dump())
    db.add(connection)
    create_notification(db, payload.recipient_id, "New connection request", f"{current_user.full_name} sent you a connection request.")
    db.commit()
    db.refresh(connection)
    return connection


@router.get("", response_model=list[ConnectionPublic])
def list_connections(current_user: CurrentUser, db: DbSession, status_filter: str | None = None) -> list[Connection]:
    query = select(Connection).where(or_(Connection.sender_id == current_user.id, Connection.recipient_id == current_user.id))
    if status_filter:
        query = query.where(Connection.status == status_filter)
    return list(db.scalars(query.order_by(Connection.created_at.desc()).limit(100)))


@router.patch("/{connection_id}", response_model=ConnectionPublic)
def decide_connection(connection_id: int, payload: ConnectionDecision, current_user: CurrentUser, db: DbSession) -> Connection:
    connection = db.get(Connection, connection_id)
    if connection is None:
        raise HTTPException(status_code=404, detail="Connection request not found")
    if connection.recipient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the recipient can accept or reject this request")
    if connection.status != "pending":
        raise HTTPException(status_code=409, detail="This request has already been decided")
    connection.status = payload.status
    create_notification(db, connection.sender_id, "Connection request updated", f"Your request was {payload.status}.")
    db.commit()
    db.refresh(connection)
    return connection

