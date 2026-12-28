from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    industry: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=5000)
    website: str | None = Field(default=None, max_length=255)
    location: str | None = Field(default=None, max_length=160)


class CompanyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    industry: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=5000)
    website: str | None = Field(default=None, max_length=255)
    location: str | None = Field(default=None, max_length=160)


class CompanyPublic(CompanyCreate):
    id: int
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
