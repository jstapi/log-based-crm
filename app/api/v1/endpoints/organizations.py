from fastapi import APIRouter, Depends, status
from app.api.deps import get_uow, get_current_user
from app.db.uow import UnitOfWork
from app.models.user import User
from app.schemas.organization import OrganizationCreate, OrganizationResponse
from app.services.organization import OrganizationService

router = APIRouter(prefix="/organizations", tags=["organizations"])

@router.post("/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    service = OrganizationService(uow)
    org = await service.create_organization(data, current_user.id)
    await uow.commit()
    return org