from typing import Optional
from uuid import UUID

from sqlalchemy import select

from app.repositories.base import BaseRepository
from app.models.organization import Organization

class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self, session):
        super().__init__(Organization, session)

    async def get_by_slug(self, slug: str):
        stmt = select(Organization).where(Organization.slug == slug)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, id: UUID) -> Optional[Organization]:
        """Get organization by ID without tenant filtering."""
        stmt = select(Organization).where(Organization.id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def update_organization(self, org_id: UUID, data: dict) -> Optional[Organization]:
        """Update organization by ID."""
        org = await self.get_by_id(org_id)
        if not org:
            return None
        for key, value in data.items():
            setattr(org, key, value)
        await self.session.flush()
        return org

    async def delete_organization(self, org_id: UUID) -> bool:
        """Delete organization by ID."""
        org = await self.get_by_id(org_id)
        if not org:
            return False
        await self.session.delete(org)
        await self.session.flush()
        return True