from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ConnectionCreate(BaseModel):
    recipient_id: int
    requirement_id: int | None = None
    service_id: int | None = None
    message: str = Field(default="", max_length=2000)


class ConnectionDecision(BaseModel):
    status: Literal["accepted", "rejected"]


class ConnectionPublic(BaseModel):
    id: int
    sender_id: int
    recipient_id: int
    requirement_id: int | None
    service_id: int | None
    message: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

