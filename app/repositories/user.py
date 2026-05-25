from datetime import datetime
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.repositories.base import BaseRepository

class UserRepository(BaseRepository[User]):
    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self, data: dict) -> User:
        return await self.create(data)

    async def update_failed_attempts(self, user: User, attempts: int) -> None:
        user.failed_login_attempts = attempts
        await self.session.flush()

    async def lock_account(self, user: User, until: datetime) -> None:
        user.locked_until = until
        await self.session.flush()

    async def activate_user(self, user: User) -> None:
        user.is_active = True
        await self.session.flush()