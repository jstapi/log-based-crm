from app.models.task import Task
from app.repositories.tenant_aware import TenantAwareRepository

class TaskRepository(TenantAwareRepository[Task]):
    def __init__(self, session):
        super().__init__(Task, session)