from app.models.client import Client
from app.repositories.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession


class ClientRepository(BaseRepository[Client]):
    def __init__(self, session: AsyncSession):
        super().__init__(Client, session)

    # Custom methods can be added here, e.g., search