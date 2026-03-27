from datetime import datetime
from enum import StrEnum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.project import Project as ProjectRead
from app.schemas.user import UserBase


class OrgRole(StrEnum):
    OWNER = "owner"
    MEMBER = "member"
    VIEWER = "viewer"


class OrgBase(BaseModel):
    name: str
    description: Optional[str] = None


class OrgCreate(OrgBase):
    pass


class OrgUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class OrgInviteMember(BaseModel):
    email: EmailStr
    role: OrgRole = OrgRole.MEMBER


class OrgInvite(BaseModel):
    members: List[OrgInviteMember]  # existing users to invite as members


class OrgMemberRoleUpdate(BaseModel):
    role: OrgRole


class OrgMemberRead(UserBase):
    id: UUID
    role: OrgRole
    is_creator: bool = False


class Org(OrgBase):
    id: UUID = Field(validation_alias="public_id")
    created_by: UUID = Field(validation_alias="creator_public_id")
    created_at: datetime
    projects: List[ProjectRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
