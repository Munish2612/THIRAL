from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MentorProfileCreate(BaseModel):
    bio: str = Field(default="", max_length=4000)
    expertise: list[str] = Field(default_factory=list, max_length=40)
    availability: str | None = Field(default=None, max_length=180)


class MentorProfilePublic(BaseModel):
    id: int
    user_id: int
    bio: str
    expertise: list[str]
    availability: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MentorshipRequestCreate(BaseModel):
    mentor_id: int
    message: str = Field(min_length=10, max_length=3000)


class MentorshipDecision(BaseModel):
    status: Literal["accepted", "rejected"]


class MentorshipRequestPublic(BaseModel):
    id: int
    requester_id: int
    mentor_id: int
    message: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
