from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID

class InviteCreate(BaseModel):
    title: str
    description: Optional[str] = None
    role_id: Optional[UUID] = None
    expires_at: Optional[datetime] = None
    max_uses: Optional[int] = None

class InviteUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    role_id: Optional[UUID] = None
    expires_at: Optional[datetime] = None
    max_uses: Optional[int] = None

class InviteResponse(BaseModel):
    id: UUID
    title: str
    token: str
    description: Optional[str] = None
    role_id: Optional[UUID] = None
    expires_at: Optional[datetime] = None
    max_uses: Optional[int] = None
    used_count: int
    is_active: bool