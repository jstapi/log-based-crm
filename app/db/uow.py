from app.repositories.user import UserRepository
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.verification_token import VerificationTokenRepository
from app.repositories.client import ClientRepository
from app.repositories.deal import DealRepository
from app.repositories.task import TaskRepository
from app.repositories.note import NoteRepository
from app.repositories.organization import OrganizationRepository
from app.repositories.organization_member import OrganizationMemberRepository
from app.repositories.role import RoleRepository
from app.repositories.invite import InviteRepository
from sqlalchemy.ext.asyncio import AsyncSession

class UnitOfWork:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session)
        self.refresh_tokens = RefreshTokenRepository(session)
        self.verification_tokens = VerificationTokenRepository(session)
        self.clients = ClientRepository(session)
        self.deals = DealRepository(session)
        self.tasks = TaskRepository(session)
        self.notes = NoteRepository(session)
        self.organizations = OrganizationRepository(session)
        self.roles = RoleRepository(session)
        self.organization_members = OrganizationMemberRepository(session)
        self.invites = InviteRepository(session)
        # add others as needed

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            await self.session.commit()
        else:
            await self.session.rollback()
        await self.session.close()