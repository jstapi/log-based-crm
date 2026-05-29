from app.models.note import Note
from app.repositories.tenant_aware import TenantAwareRepository

class NoteRepository(TenantAwareRepository[Note]):
    def __init__(self, session):
        super().__init__(Note, session)