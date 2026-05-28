from app.models.organization import Organization
from app.repositories.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession

class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self, session: AsyncSession):
        super().__init__(Organization, session)