from uuid import UUID

from app.core.exceptions import NotFoundException
from app.db.uow import UnitOfWork
from app.models.role import Role
from app.schemas.role import RoleCreate, RoleUpdate
from typing import List

class RoleService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_role(self, org_id: UUID, data: RoleCreate) -> Role:
        payload = data.model_dump(exclude_unset=True)
        payload.update({"organization_id": org_id})
        return await self.uow.roles.create(payload)
    
    async def get_role(self, org_id: UUID, role_id: UUID) -> Role:
        role = await self.uow.roles.get_by_id(role_id, organization_id=org_id)
        if not role:
            raise NotFoundException("Role not found")
        return role
    
    async def update_role(self, org_id: UUID, role_id: UUID, data: RoleUpdate) -> Role:
        role = await self.get_role(org_id, role_id)
        return await self.uow.roles.update(role, data.model_dump(exclude_unset=True))
    
    async def delete_role(self, org_id: UUID, role_id: UUID) -> None:
        role = await self.get_role(org_id, role_id)
        await self.uow.roles.delete(role)

    async def list_roles(self, org_id: UUID, skip: int = 0, limit: int = 100) -> List[Role]:
        return await self.uow.roles.list_by_organization_id(organization_id=org_id, skip=skip, limit=limit)