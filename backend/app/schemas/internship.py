from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InternshipCreate(BaseModel):
    company_id: int
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=10, max_length=8000)
    required_skills: list[str] = Field(default_factory=list, max_length=50)
    location: str | None = Field(default=None, max_length=160)


class InternshipUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    description: str | None = Field(default=None, min_length=10, max_length=8000)
    required_skills: list[str] | None = Field(default=None, max_length=50)
    location: str | None = Field(default=None, max_length=160)
    status: str | None = Field(default=None, pattern="^(open|closed)$")


class InternshipPublic(BaseModel):
    id: int
    company_id: int
    posted_by: int
    title: str
    description: str
    required_skills: list[str]
    location: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
