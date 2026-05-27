from uuid import UUID
from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.refresh_token import RefreshToken
from app.repositories.base import BaseRepository

class RefreshTokenRepository(BaseRepository[RefreshToken]):
    def __init__(self, session: AsyncSession):
        super().__init__(RefreshToken, session)

    async def save_token(self, user_id: UUID, token_hash: str, family: str, expires_at: datetime,
                         version: int = 1) -> RefreshToken:
        return await self.create({
            "user_id": user_id,
            "token_hash": token_hash,
            "family": family,
            "expires_at": expires_at,
            "version": version,
            "is_revoked": False,
        })

    async def get_latest_version_in_family(self, family: str) -> int | None:
        stmt = select(RefreshToken.version).where(
            RefreshToken.family == family,
            RefreshToken.is_revoked == False
        ).order_by(RefreshToken.version.desc()).limit(1)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def revoke_family(self, family: str) -> None:
        stmt = update(RefreshToken).where(RefreshToken.family == family).values(is_revoked=True)
        await self.session.execute(stmt)
        await self.session.flush()

    async def get_by_token_hash(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def revoke_token(self, token: RefreshToken) -> None:
        token.is_revoked = True
        await self.session.flush()

    async def revoke_all_for_user(self, user_id: UUID) -> None:
        stmt = update(RefreshToken).where(RefreshToken.user_id == user_id).values(is_revoked=True)
        await self.session.execute(stmt)
        await self.session.flush()