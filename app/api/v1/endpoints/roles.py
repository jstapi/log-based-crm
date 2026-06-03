from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_current_organization, get_role_service
from app.models.organization import Organization
from app.schemas.role import RoleCreate, RoleResponse, RoleUpdate
from app.services.role import RoleService
from typing import List

router = APIRouter(prefix="/roles", tags=["roles"])

@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    data: RoleCreate,
    currect_org: Organization = Depends(get_current_organization),
    service: RoleService = Depends(get_role_service)
):
    role = await service.create_role(currect_org.id, data)
    return role

@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(
    role_id: UUID,
    currect_org: Organization = Depends(get_current_organization),
    service: RoleService = Depends(get_role_service)
):
    role = await service.get_role(currect_org.id, role_id)
    return role

@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: UUID,
    currect_org: Organization = Depends(get_current_organization),
    service: RoleService = Depends(get_role_service)
):
    await service.delete_role(currect_org.id, role_id)

@router.put("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: UUID,
    data: RoleUpdate,
    currect_org: Organization = Depends(get_current_organization),
    service: RoleService = Depends(get_role_service)
):
    role = await service.update_role(currect_org.id, role_id, data)
    return role

@router.get('/', response_model=List[RoleResponse])
async def list_roles(
    skip: int = 0,
    limit: int = 100,
    currect_org: Organization = Depends(get_current_organization),
    service: RoleService = Depends(get_role_service)
):
    roles = await service.list_roles(currect_org.id, skip, limit)
    return roles