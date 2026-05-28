from app.models.organization_member import OrganizationMember
from app.repositories.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession

class OrganizationMemberRepository(BaseRepository[OrganizationMember]):
    def __init__(self, session: AsyncSession):
        super().__init__(OrganizationMember, session)