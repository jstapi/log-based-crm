import uuid
from typing import Optional

from app.core.exceptions import NotFoundException, AppException, ForbiddenException
from app.core.permissions import ALL_PERMISSIONS, PERM_ORG_UPDATE, PERM_ORG_DELETE
from app.db.uow import UnitOfWork
from app.models.organization import Organization
from app.models.role import Role
from app.schemas.organization import OrganizationCreate
from app.services.permission import PermissionService
from app.utils.slug import generate_unique_slug
from typing import List
from uuid import UUID
from app.models.organization_member import OrganizationMember

class OrganizationService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_organization(
        self,
        data: OrganizationCreate,
        owner_id: uuid.UUID
    ) -> Organization:

        owner = await self.uow.users.get_by_id(owner_id)
        if not owner:
            raise NotFoundException("User not found")
        if not owner.is_active:
            raise AppException("User is not active", status_code=400)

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
            "member:view", "report:view", "org:view",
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
            "task:view", "task:create", "task:update", "task:delete",
            "report:view", "org:view",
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

        await self.uow.session.refresh(organization)
        return organization

    async def get_user_memberships(self, user_id: UUID) -> List[OrganizationMember]:
        """Return all memberships of a user."""
        return await self.uow.organization_members.get_by_user_id(user_id)

    async def get_org_members(self, org_id: UUID) -> List[OrganizationMember]:
        """Return all members of an organization (with user and role details)."""
        return await self.uow.organization_members.get_by_organization_id(org_id)

    async def get_membership(self, user_id: UUID, org_id: UUID) -> Optional[OrganizationMember]:
        """Return a specific membership by user and organization."""
        return await self.uow.organization_members.get_by_user_and_organization(user_id, org_id)

    async def get_organization_by_id(self, org_id: UUID) -> Organization:
        """Get organization by ID (no permission check – callers must verify membership)."""
        org = await self.uow.organizations.get_by_id(org_id)
        if not org:
            raise NotFoundException("Organization not found")
        return org

    async def update_organization(
            self,
            org_id: UUID,
            update_data: dict,
            requesting_membership: OrganizationMember,
    ) -> Organization:
        """
        Update organization name/description.
        Requires 'org:update' permission.
        """
        # Permission check
        perm_service = PermissionService(self.uow)
        await perm_service.require_permission(requesting_membership, PERM_ORG_UPDATE)

        org = await self.get_organization_by_id(org_id)
        # Ensure the membership belongs to this organization
        if requesting_membership.organization_id != org_id:
            raise ForbiddenException("Cannot update organization you are not a member of")

        updated = await self.uow.organizations.update_organization(org_id, update_data)
        if not updated:
            raise NotFoundException("Organization not found")
        return updated

    async def delete_organization(
            self,
            org_id: UUID,
            requesting_membership: OrganizationMember,
    ) -> None:
        """
        Delete organization. Requires 'org:delete' permission.
        Cascading delete will remove all related data (clients, deals, members, etc.)
        """
        perm_service = PermissionService(self.uow)
        await perm_service.require_permission(requesting_membership, PERM_ORG_DELETE)

        if requesting_membership.organization_id != org_id:
            raise ForbiddenException("Cannot delete organization you are not a member of")

        success = await self.uow.organizations.delete_organization(org_id)
        if not success:
            raise NotFoundException("Organization not found")

    async def get_current_organization_by_slug(self, slug: str) -> Organization:
        """Retrieve organization by slug (without membership check)."""
        org = await self.uow.organizations.get_by_slug(slug)
        if not org:
            raise NotFoundException("Organization not found")
        return org

    async def list_user_organizations(self, user_id: UUID) -> List[Organization]:
        """Return all organizations the user belongs to (as Organization objects)."""
        memberships = await self.uow.organization_members.get_by_user_id(user_id)
        org_ids = [m.organization_id for m in memberships]
        orgs = []
        for org_id in org_ids:
            org = await self.uow.organizations.get_by_id(org_id)
            if org:
                orgs.append(org)
        return orgs
    
    async def get_org_roles(self, org_id: UUID) -> List[Role]:
        """Return all roles of an organization."""
        return await self.uow.roles.list_by_organization_id(org_id)