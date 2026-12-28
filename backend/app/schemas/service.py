from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ServiceCreate(BaseModel):
    company_id: int
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=10, max_length=5000)
    category: str = Field(min_length=2, max_length=120)
    skills: list[str] = Field(default_factory=list, max_length=40)
    location: str | None = Field(default=None, max_length=160)


class ServiceUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    category: str | None = Field(default=None, min_length=2, max_length=120)
    skills: list[str] | None = Field(default=None, max_length=40)
    location: str | None = Field(default=None, max_length=160)
    is_active: bool | None = None


class ServicePublic(BaseModel):
    id: int
    company_id: int
    title: str
    description: str
    category: str
    skills: list[str]
    location: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
