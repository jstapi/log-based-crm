from typing import List
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    status,
)

from app.api.deps import (
    get_current_user,
    get_uow,
    require_permission,
)
from app.db.uow import UnitOfWork
from app.models.user import User
from app.schemas.organization import (
    MemberResponse,
    OrganizationCreate,
    OrganizationResponse,
    OrganizationUpdate,
    RoleResponse,
)
from app.services.organization import OrganizationService
from app.services.permission import PermissionService

router = APIRouter(
    prefix="/organizations",
    tags=["organizations"],
)


def build_org_response(org) -> OrganizationResponse:
    """
    Explicit DTO mapping.

    Do not return ORM entities directly from endpoints.
    """

    return OrganizationResponse(
        id=org.id,
        name=org.name,
        slug=org.slug,
        plan=org.plan,
        description=org.description,
        created_at=org.created_at,
        updated_at=org.updated_at,
    )


@router.post(
    "/",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_organization(
    data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    service = OrganizationService(uow)

    org = await service.create_organization(
        data=data,
        owner_id=current_user.id,
    )
    await uow.session.refresh(org)
    return build_org_response(org)


@router.get(
    "/me",
    response_model=List[OrganizationResponse],
)
async def list_my_organizations(
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    service = OrganizationService(uow)

    organizations = await service.list_user_organizations(
        current_user.id
    )

    return [
        build_org_response(org)
        for org in organizations
    ]


@router.get(
    "/me/memberships",
    response_model=List[MemberResponse],
)
async def get_user_memberships(
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    service = OrganizationService(uow)

    memberships = await service.get_user_memberships(
        current_user.id
    )

    return [
        MemberResponse.from_membership(membership)
        for membership in memberships
    ]


@router.get(
    "/current",
    response_model=OrganizationResponse,
)
async def get_current_organization(
    x_organization_slug: str = Header(
        ...,
        alias="X-Organization-Slug",
    ),
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    """
    Return current organization by slug from header.

    Required header:
    X-Organization-Slug: your-org-slug
    """

    org = await uow.organizations.get_by_slug(
        x_organization_slug
    )

    if org is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    membership = await uow.organization_members.get_by_user_and_organization(
        current_user.id,
        org.id,
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization",
        )

    permission_service = PermissionService(uow)

    await permission_service.require_permission(
        membership,
        "org:view",
    )

    return build_org_response(org)


@router.get(
    "/{org_id}",
    response_model=OrganizationResponse,
)
async def get_organization(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    membership = await uow.organization_members.get_by_user_and_organization(
        current_user.id,
        org_id,
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization",
        )

    permission_service = PermissionService(uow)

    await permission_service.require_permission(
        membership,
        "org:view",
    )

    service = OrganizationService(uow)

    org = await service.get_organization_by_id(org_id)

    if org is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    return build_org_response(org)


@router.put(
    "/{org_id}",
    response_model=OrganizationResponse,
)
async def update_organization(
    org_id: UUID,
    update_data: OrganizationUpdate,
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    membership = await uow.organization_members.get_by_user_and_organization(
        current_user.id,
        org_id,
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization",
        )

    permission_service = PermissionService(uow)

    await permission_service.require_permission(
        membership,
        "org:update",
    )

    update_payload = update_data.model_dump(
        exclude_none=True
    )

    if not update_payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    service = OrganizationService(uow)

    updated_org = await service.update_organization(
        org_id=org_id,
        update_data=update_payload,
        requesting_membership=membership,
    )

    await uow.session.refresh(updated_org)
    return build_org_response(updated_org)


@router.delete(
    "/{org_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_organization(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    membership = await uow.organization_members.get_by_user_and_organization(
        current_user.id,
        org_id,
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization",
        )

    permission_service = PermissionService(uow)

    await permission_service.require_permission(
        membership,
        "org:delete",
    )

    service = OrganizationService(uow)

    await service.delete_organization(
        org_id=org_id,
        requesting_membership=membership,
    )

    return None


@router.get(
    "/{org_id}/members",
    response_model=List[MemberResponse],
)
async def get_org_members(
    org_id: UUID,
    _: None = Depends(
        require_permission("member:view")
    ),
    uow: UnitOfWork = Depends(get_uow),
):
    service = OrganizationService(uow)

    memberships = await service.get_org_members(
        org_id
    )

    return [
        MemberResponse.from_membership(membership)
        for membership in memberships
    ]

@router.get("/{org_id}/roles", response_model=List[RoleResponse])
async def get_org_roles(
    org_id: UUID,
    _: None = Depends(require_permission("role:view")),
    uow: UnitOfWork = Depends(get_uow),
):
    service = OrganizationService(uow)

    roles = await service.get_org_roles(org_id)

    return [
        RoleResponse.from_role(role)
        for role in roles
    ]