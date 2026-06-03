from pydantic import BaseModel
from uuid import UUID

class UserShortResponse(BaseModel):
    id: UUID
    email: str
    full_name: str | None = None


class RoleResponse(BaseModel):
    id: UUID
    name: str


class OrganizationMemberResponse(BaseModel):
    user_id: UUID
    organization_id: UUID
    role_id: UUID

    user: UserShortResponse
    role: RoleResponse