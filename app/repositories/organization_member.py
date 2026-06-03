from app.models.organization_member import OrganizationMember
from app.repositories.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from typing import List, Optional
from sqlalchemy.orm import selectinload

class OrganizationMemberRepository(BaseRepository[OrganizationMember]):
    def __init__(self, session: AsyncSession):
        super().__init__(OrganizationMember, session)

    async def get_by_user_id(self, user_id: UUID) -> List[OrganizationMember]:
        stmt = select(OrganizationMember).where(
            OrganizationMember.user_id == user_id
        ).options(
            selectinload(OrganizationMember.user),
            selectinload(OrganizationMember.role),
            selectinload(OrganizationMember.organization)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_organization_id(self, org_id: UUID) -> List[OrganizationMember]:
        stmt = select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id
        ).options(
            selectinload(OrganizationMember.user),
            selectinload(OrganizationMember.role)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_user_and_organization(
        self, user_id: UUID, org_id: UUID
    ) -> Optional[OrganizationMember]:
        stmt = select(OrganizationMember).where(
            OrganizationMember.user_id == user_id,
            OrganizationMember.organization_id == org_id
        ).options(
            selectinload(OrganizationMember.user),
            selectinload(OrganizationMember.role),
            selectinload(OrganizationMember.organization)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_role(
            self, role_id: UUID, member: OrganizationMember
    ) -> OrganizationMember:
        member.role_id = role_id