from app.models.deal import Deal
from app.repositories.tenant_aware import TenantAwareRepository

class DealRepository(TenantAwareRepository[Deal]):
    def __init__(self, session):
        super().__init__(Deal, session)