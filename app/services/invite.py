from datetime import UTC, datetime
import secrets
from typing import Optional
from uuid import UUID
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BadRequestException, NotFoundException
from app.db.uow import UnitOfWork
from app.models import OrganizationMember
from app.models.invite import Invite
from app.schemas.invite import InviteCreate, InviteUpdate


class InviteService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_invite(self, org_id: UUID, data: InviteCreate, created_by_user_id: Optional[UUID] = None) -> Invite:
        organization = await self.uow.organizations.get_by_id(org_id)
        if not organization:
            raise NotFoundException("Organization not found")

        token = secrets.token_urlsafe(32)
        payload = data.model_dump(exclude_unset=True)
        payload.update({
            "organization_id": org_id,
            "created_by_user_id": created_by_user_id,
            "token": token,
        })

        return await self.uow.invites.create(payload)

    async def get_invite(self, org_id: UUID, invite_id: UUID) -> Invite:
        invite = await self.uow.invites.get_by_id(invite_id, organization_id=org_id)
        if not invite:
            raise NotFoundException("Invite not found")
        return invite
    
    async def list_invites(self, org_id: UUID, skip: int, limit: int) -> list[Invite]:
        return await self.uow.invites.list_by_org_id(org_id, skip, limit)

    async def update_invite(self, org_id: UUID, invite_id: UUID, data: InviteUpdate) -> Invite:
        invite = await self.get_invite(org_id, invite_id)
        return await self.uow.invites.update(invite, data.model_dump(exclude_unset=True))

    async def delete_invite(self, org_id: UUID, invite_id: UUID) -> None:
        invite = await self.get_invite(org_id, invite_id)
        await self.uow.invites.delete(invite)

    async def accept_invite(self, token: str, user_id: UUID) -> OrganizationMember:
        async with self.uow:
            invite = await self.uow.invites.get_by_token_for_update(token)
            if not invite:
                raise NotFoundException("Invite not found")

            self._validate_invite(invite)

            try:
                membership = await self.uow.organization_members.create(
                    {
                        "user_id": user_id,
                        "organization_id": invite.organization_id,
                        "role_id": invite.role_id
                    }
                )
            except IntegrityError:
                raise BadRequestException("User already belongs to organization")

            await self.uow.invites.increment_usage(invite)

            return membership

    def _validate_invite(self, invite: Invite) -> None:
        if not invite.is_active:
            raise BadRequestException("Invite is not active")

        if invite.expires_at and invite.expires_at < datetime.now(UTC):
            raise BadRequestException("Invite has expired")

        if invite.max_uses is not None and invite.used_count >= invite.max_uses:
            raise BadRequestException("Invite usage limit reached")