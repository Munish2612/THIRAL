from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ApplicationCreate(BaseModel):
    cover_message: str = Field(default="", max_length=4000)


class ApplicationStatusUpdate(BaseModel):
    status: Literal["under_review", "shortlisted", "selected", "rejected"]


class ApplicationPublic(BaseModel):
    id: int
    applicant_id: int
    job_id: int | None
    internship_id: int | None
    cover_message: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

