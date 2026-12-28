from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RequirementCreate(BaseModel):
    company_id: int | None = None
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=10, max_length=5000)
    industry: str = Field(min_length=2, max_length=120)
    required_skills: list[str] = Field(default_factory=list, max_length=40)
    location: str | None = Field(default=None, max_length=160)


class RequirementUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    industry: str | None = Field(default=None, min_length=2, max_length=120)
    required_skills: list[str] | None = Field(default=None, max_length=40)
    location: str | None = Field(default=None, max_length=160)
    status: str | None = Field(default=None, pattern="^(open|closed)$")


class RequirementPublic(BaseModel):
    id: int
    created_by: int
    company_id: int | None
    title: str
    description: str
    industry: str
    required_skills: list[str]
    location: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
