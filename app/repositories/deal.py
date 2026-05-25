from app.models.deal import Deal
from app.repositories.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession

class DealRepository(BaseRepository[Deal]):
    def __init__(self, session: AsyncSession):
        super().__init__(Deal, session)