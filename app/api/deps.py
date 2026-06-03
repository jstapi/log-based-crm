from fastapi import Depends, HTTPException, status, Header, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import User
from app.repositories.user import UserRepository

from uuid import UUID
from typing import Optional

from app.db.session import AsyncSessionLocal
from app.db.uow import UnitOfWork
from typing import AsyncGenerator

from app.models.organization import Organization
from app.models.organization_member import OrganizationMember

from app.services.invite import InviteService
from app.services.role import RoleService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_db),
) -> User:
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    repo = UserRepository(session)
    user = await repo.get_by_id(UUID(user_id))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User inactive or not found")
    return user

async def get_uow() -> AsyncGenerator[UnitOfWork, None]:
    async with AsyncSessionLocal() as session:
        uow = UnitOfWork(session)
        try:
            yield uow
            await uow.commit()
        except Exception:
            await uow.rollback()
            raise

async def get_current_organization(
    request: Request,
    x_organization_slug: Optional[str] = Header(None, alias="X-Organization-Slug"),
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
) -> Organization:
    """
    Resolve organization from header, verify membership, and store in request.state.
    Raises 404 if org not found, 403 if user not a member.
    """
    if not x_organization_slug:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Organization-Slug header is required"
        )
    org = await uow.organizations.get_by_slug(x_organization_slug)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    membership = await uow.organization_members.get_by_user_and_organization(current_user.id, org.id)
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a member of this organization"
        )
    # Store for later use in other dependencies
    request.state.org = org
    request.state.membership = membership
    return org

async def get_current_membership(
    request: Request,
    current_org: Organization = Depends(get_current_organization),
) -> OrganizationMember:
    """Return the membership record already fetched by get_current_organization."""
    membership = getattr(request.state, "membership", None)
    if not membership:
        # Fallback (should never happen if get_current_organization ran)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No membership found")
    return membership

def require_permission(permission: str):
    """Dependency factory to check a permission against current membership."""
    async def permission_checker(
        membership: OrganizationMember = Depends(get_current_membership),
        uow: UnitOfWork = Depends(get_uow),
    ) -> None:
        from app.services.permission import PermissionService
        perm_service = PermissionService(uow)
        await perm_service.require_permission(membership, permission)
    return permission_checker

def get_invite_service(uow: UnitOfWork = Depends(get_uow)) -> InviteService:
    return InviteService(uow)

def get_role_service(uow: UnitOfWork = Depends(get_uow)) -> RoleService:
    return RoleService(uow)