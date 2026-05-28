import uuid
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import ALL_PERMISSIONS
from app.core.exceptions import AppException
from app.db.uow import UnitOfWork
from app.models.organization import Organization
from app.models.role import Role
from app.models.organization_member import OrganizationMember
from app.schemas.organization import OrganizationCreate
from app.utils.slug import generate_unique_slug

class OrganizationService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_organization(
        self,
        data: OrganizationCreate,
        owner_id: uuid.UUID
    ) -> Organization:
        """Create organization"""
        slug = await generate_unique_slug(
            base_text=data.name,
            model=Organization,
            session=self.uow.session,
            slug_field="slug",
            max_length=100,
        )

        org_dict = {
            "name": data.name,
            "slug": slug,
            "plan": "free",
            "description": data.description,
        }
        organization = await self.uow.organizations.create(org_dict)

        root_role = await self.uow.roles.create({
            "organization_id": organization.id,
            "title": "Root",
            "permissions": ALL_PERMISSIONS,
            "is_root": True,
        })

        manager_permissions = [
            "client:create", "client:update", "client:delete", "client:view",
            "deal:create", "deal:update", "deal:delete", "deal:view",
            "task:create", "task:update", "task:delete", "task:view", "task:assign",
            "member:view", "report:view",
        ]
        manager_role = await self.uow.roles.create({
            "organization_id": organization.id,
            "title": "Manager",
            "permissions": manager_permissions,
            "is_root": False,
        })

        member_permissions = [
            "client:view",
            "deal:view",
            "task:view", "task:create", "task:update", "task:delete",  # his tasks
            "report:view",
        ]
        member_role = await self.uow.roles.create({
            "organization_id": organization.id,
            "title": "Member",
            "permissions": member_permissions,
            "is_root": False,
        })

        await self.uow.organization_members.create({
            "user_id": owner_id,
            "organization_id": organization.id,
            "role_id": root_role.id,
        })

        return organization