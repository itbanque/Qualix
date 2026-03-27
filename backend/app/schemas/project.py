from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    org_id: UUID


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class Project(ProjectBase):
    id: UUID = Field(validation_alias="public_id")
    org_id: UUID = Field(validation_alias="org_public_id")
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
