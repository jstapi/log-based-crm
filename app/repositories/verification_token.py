from datetime import datetime
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.verification_token import VerificationToken
from app.repositories.base import BaseRepository

class VerificationTokenRepository(BaseRepository[VerificationToken]):
    def __init__(self, session: AsyncSession):
        super().__init__(VerificationToken, session)

    async def get_by_token_hash_and_type(self, token_hash: str, token_type: str) -> VerificationToken | None:
        stmt = select(VerificationToken).where(
            VerificationToken.token_hash == token_hash,
            VerificationToken.type == token_type
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()