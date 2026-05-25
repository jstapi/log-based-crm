from pydantic import BaseModel
from uuid import UUID

class DealWonEvent(BaseModel):
    deal_id: UUID