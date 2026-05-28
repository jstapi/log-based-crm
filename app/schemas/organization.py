from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, List

class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    description: Optional[str] = Field(None, max_length=1000)

class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    plan: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class RoleResponse(BaseModel):
    id: UUID
    title: str
    is_root: bool
    permissions: List[str]

    class Config:
        from_attributes = True

class OrganizationWithRolesResponse(OrganizationResponse):
    roles: List[RoleResponse]