from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional, List

from app.models import OrganizationMember


class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    description: Optional[str] = Field(None, max_length=1000)

class OrganizationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    plan: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

class RoleResponse(BaseModel):
    id: UUID
    title: str
    is_root: bool
    permissions: List[str]

    class Config:
        from_attributes = True

class OrganizationWithRolesResponse(OrganizationResponse):
    roles: List[RoleResponse]

class MemberResponse(BaseModel):
    id: UUID
    user_id: UUID
    user_email: str
    user_full_name: str
    organization_id: UUID
    role_id: UUID
    role_title: str
    joined_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

    @classmethod
    def from_membership(cls, membership: OrganizationMember):
        return cls(
            id=membership.id,
            user_id=membership.user_id,
            user_email=membership.user.email,
            user_full_name=membership.user.full_name,
            organization_id=membership.organization_id,
            role_id=membership.role_id,
            role_title=membership.role.title,
            joined_at=membership.joined_at,
            updated_at=membership.updated_at,
        )

class OrganizationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128)
    description: Optional[str] = Field(None, max_length=1000)