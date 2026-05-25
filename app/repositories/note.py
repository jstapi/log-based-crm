from app.models.note import Note
from app.repositories.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession

class NoteRepository(BaseRepository[Note]):
    def __init__(self, session: AsyncSession):
        super().__init__(Note, session)