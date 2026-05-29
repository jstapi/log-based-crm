from typing import List, Optional
from uuid import UUID

from app.db.uow import UnitOfWork
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate
from app.core.exceptions import NotFoundException

class ClientService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_client(self, org_id: UUID, data: ClientCreate) -> Client:
        return await self.uow.clients.create(data.model_dump(), organization_id=org_id)

    async def get_client(self, org_id: UUID, client_id: UUID) -> Client:
        client = await self.uow.clients.get_by_id(client_id, organization_id=org_id)
        if not client:
            raise NotFoundException("Client not found in this organization")
        return client

    async def list_clients(self, org_id: UUID, skip: int = 0, limit: int = 100) -> List[Client]:
        return await self.uow.clients.list(organization_id=org_id, skip=skip, limit=limit)

    async def update_client(self, org_id: UUID, client_id: UUID, data: ClientUpdate) -> Client:
        client = await self.get_client(org_id, client_id)
        update_dict = data.model_dump(exclude_unset=True)
        return await self.uow.clients.update(client, update_dict)

    async def delete_client(self, org_id: UUID, client_id: UUID) -> None:
        client = await self.get_client(org_id, client_id)
        await self.uow.clients.delete(client)