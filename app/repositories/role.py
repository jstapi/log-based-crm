from app.models.role import Role
from app.repositories.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession

class RoleRepository(BaseRepository[Role]):
    def __init__(self, session: AsyncSession):
        super().__init__(Role, session)