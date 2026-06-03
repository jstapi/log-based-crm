from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invite import Invite
from app.repositories.base import BaseRepository
from uuid import UUID


class InviteRepository(BaseRepository[Invite]):

    def __init__(self, session: AsyncSession):
        super().__init__(Invite, session)

    async def get_by_token(self, token: str) -> Invite | None:
        stmt = (select(Invite).where(Invite.token == token))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def increment_usage(self, invite: Invite) -> None:
        invite.used_count += 1

        if invite.max_uses is not None and invite.used_count >= invite.max_uses:
            invite.is_active = False

        await self.session.flush()

    async def activate(self, invite: Invite) -> None:
        invite.is_active = True
        await self.session.flush()

    async def deactivate(self, invite: Invite) -> None:
        invite.is_active = False
        await self.session.flush()

    async def get_by_token_for_update(self, token: str) -> Invite | None:
        stmt = (select(Invite).where(Invite.token == token).with_for_update())
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def list_by_org_id(self, org_id: UUID, skip: int, limit: int) -> list[Invite]:
        stmt = (select(Invite).where(Invite.organization_id == org_id).offset(skip).limit(limit))
        result = await self.session.execute(stmt)
        return result.scalars().all()