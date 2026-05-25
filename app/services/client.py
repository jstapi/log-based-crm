from typing import List, Optional
from uuid import UUID

from app.db.uow import UnitOfWork
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate
from app.core.exceptions import NotFoundException

class ClientService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_client(self, data: ClientCreate) -> Client:
        # business rule: name must be unique? ...
        client = await self.uow.clients.create(data.model_dump())
        # No commit here – done at UoW exit
        return client

    async def get_client(self, client_id: UUID) -> Client:
        client = await self.uow.clients.get_by_id(client_id)
        if not client:
            raise NotFoundException("Client not found")
        return client

    async def list_clients(self, skip: int = 0, limit: int = 100) -> List[Client]:
        return await self.uow.clients.list(skip=skip, limit=limit)