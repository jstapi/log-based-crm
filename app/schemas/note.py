from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional


class NoteBase(BaseModel):
    content: str
    client_id: Optional[UUID] = None
    deal_id: Optional[UUID] = None
    task_id: Optional[UUID] = None
    author_id: Optional[UUID] = None


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    content: Optional[str] = None
    client_id: Optional[UUID] = None
    deal_id: Optional[UUID] = None
    task_id: Optional[UUID] = None


class NoteResponse(NoteBase):
    id: UUID
    organization_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
