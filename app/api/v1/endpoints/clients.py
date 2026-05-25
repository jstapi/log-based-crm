from uuid import UUID

from fastapi import APIRouter, Depends, status
from app.api.deps import get_uow, get_current_user
from app.db.uow import UnitOfWork
from app.schemas.client import ClientCreate, ClientResponse
from app.services.client import ClientService
from app.models.user import User

router = APIRouter(prefix="/clients", tags=["clients"])

@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
async def create_client(
    data: ClientCreate,
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = ClientService(uow)
    client = await service.create_client(data)
    await uow.commit()
    return client

@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: str,
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = ClientService(uow)
    client = await service.get_client(UUID(client_id))
    return client