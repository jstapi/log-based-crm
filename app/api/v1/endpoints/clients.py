from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_uow, get_current_user, get_current_organization
from app.db.uow import UnitOfWork
from app.models.user import User
from app.models.organization import Organization
from app.schemas.client import ClientCreate, ClientUpdate, ClientResponse
from app.services.client import ClientService

router = APIRouter(prefix="/clients", tags=["clients"])

@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
async def create_client(
    data: ClientCreate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),  # used for audit
):
    service = ClientService(uow)
    client = await service.create_client(current_org.id, data)
    return client

@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = ClientService(uow)
    client = await service.get_client(current_org.id, client_id)
    return client

@router.get("/", response_model=list[ClientResponse])
async def list_clients(
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = ClientService(uow)
    clients = await service.list_clients(current_org.id, skip, limit)
    return clients

@router.put("/{client_id}", response_model=ClientResponse)
async def update_client(
    client_id: UUID,
    data: ClientUpdate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = ClientService(uow)
    client = await service.update_client(current_org.id, client_id, data)
    return client

@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_client(
    client_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = ClientService(uow)
    await service.delete_client(current_org.id, client_id)