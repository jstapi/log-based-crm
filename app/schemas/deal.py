from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional

class DealBase(BaseModel):
    title: str
    value: float = 0.0
    stage: str = "new"
    client_id: Optional[UUID] = None

class DealCreate(DealBase):
    pass

class DealUpdate(DealBase):
    title: Optional[str] = None
    value: Optional[float] = None
    stage: Optional[str] = None

class DealResponse(DealBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True