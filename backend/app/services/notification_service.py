from sqlalchemy.orm import Session

from app.models import Notification


def create_notification(db: Session, user_id: int, title: str, body: str) -> Notification:
    notification = Notification(user_id=user_id, title=title, body=body)
    db.add(notification)
    return notification

