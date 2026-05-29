from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional

class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False
    due_date: Optional[datetime] = None
    assignee_id: Optional[UUID] = None
    deal_id: Optional[UUID] = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    id: UUID
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None
    assignee_id: Optional[UUID] = None
    deal_id: Optional[UUID] = None

class TaskResponse(TaskBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True