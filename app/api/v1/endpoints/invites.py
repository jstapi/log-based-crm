from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_uow, get_current_user, get_current_organization, get_invite_service
from app.db.uow import UnitOfWork
from app.models.user import User
from app.models.organization import Organization
from app.schemas.invite import InviteCreate, InviteResponse, InviteUpdate
from app.schemas.orgranization_member import OrganizationMemberResponse
from app.services.invite import InviteService

router = APIRouter(prefix="/invites", tags=["invites"])

@router.post("/", response_model=InviteResponse, status_code=status.HTTP_201_CREATED)
async def create_invite(
    data: InviteCreate,
    current_org: Organization = Depends(get_current_organization),
    current_user: User = Depends(get_current_user),
    service: InviteService = Depends(get_invite_service)
):
    invite = await service.create_invite(current_org.id, data, current_user.id)
    return invite

@router.get("/{invite_id}", response_model=InviteResponse)
async def get_invite(
    invite_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    service: InviteService = Depends(get_invite_service)
):
    invite = await service.get_invite(current_org.id, invite_id)
    return invite

@router.delete("/{invite_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_invite(
    invite_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    service: InviteService = Depends(get_invite_service)
):
    await service.delete_invite(current_org.id, invite_id)

@router.post("/accept", response_model=OrganizationMemberResponse)
async def accept_invite(
    token: str,
    current_user: User = Depends(get_current_user),
    service: InviteService = Depends(get_invite_service)
):
    membership = await service.accept_invite(token, current_user.id)
    return membership

@router.put("/{invite_id}", response_model=InviteResponse)
async def update_invite(
    invite_id: UUID,
    data: InviteUpdate,
    current_org: Organization = Depends(get_current_organization),
    service: InviteService = Depends(get_invite_service)
):
    invite = await service.update_invite(current_org.id, invite_id, data)
    return invite

@router.get("/", response_model=list[InviteResponse])
async def list_invites(
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    service: InviteService = Depends(get_invite_service)
):
    invites = await service.list_invites(current_org.id, skip, limit)
    return invites