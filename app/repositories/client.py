from app.models.client import Client
from app.repositories.tenant_aware import TenantAwareRepository
from sqlalchemy.ext.asyncio import AsyncSession

class ClientRepository(TenantAwareRepository[Client]):
    def __init__(self, session: AsyncSession):
        super().__init__(Client, session)