from typing import List, Union
from uuid import UUID
from app.db.uow import UnitOfWork
from app.models.organization_member import OrganizationMember
from app.models.role import Role
from app.core.permissions import ALL_PERMISSIONS
from app.core.exceptions import AppException, ForbiddenException

class PermissionService:
    """Service for checking and enforcing permissions based on user's membership."""

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def has_permission(
        self,
        membership: OrganizationMember,
        required_permission: str,
    ) -> bool:
        """
        Check if a membership (user + org) has a specific permission.
        Returns True if the associated role contains the permission.
        """
        # Ensure the role is loaded (relationship)
        role = membership.role
        if not role:
            # Fallback: fetch role if not loaded
            role = await self.uow.roles.get_by_id(membership.role_id)
            if not role:
                return False

        # Root role has all permissions implicitly
        if role.is_root:
            return True

        return required_permission in role.permissions

    async def require_permission(
        self,
        membership: OrganizationMember,
        required_permission: str,
    ) -> None:
        """
        Raise ForbiddenException if the membership does not have the required permission.
        """
        if not await self.has_permission(membership, required_permission):
            raise ForbiddenException(
                f"Missing required permission: {required_permission}"
            )