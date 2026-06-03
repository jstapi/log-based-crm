from pydantic import BaseModel
from uuid import UUID
from typing import List, Optional
from datetime import datetime

class RoleCreate(BaseModel):
    title: str
    permissions: List[str]


class RoleResponse(BaseModel):
    id: UUID
    title: str
    permissions: List[str]
    is_root: bool

    created_at: datetime
    updated_at: datetime

    organization_id: UUID

# TODO: add detal RoleResponse scheme


class RoleUpdate(BaseModel):
    title: Optional[str]
    permissions: Optional[List[str]]

    members_id: Optional[List[UUID]]
    invites_id: Optional[List[UUID]]