from uuid import UUID
from typing import List, Optional
from app.core.exceptions import NotFoundException
from app.db.uow import UnitOfWork
from app.models.note import Note
from app.schemas.note import NoteCreate, NoteUpdate


class NoteService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_note(self, org_id: UUID, data: NoteCreate) -> Note:
        return await self.uow.notes.create(data.model_dump(), organization_id=org_id)

    async def get_note(self, org_id: UUID, note_id: UUID) -> Note:
        note = await self.uow.notes.get_by_id(note_id, organization_id=org_id)
        if not note:
            raise NotFoundException("Note not found")
        return note

    async def list_notes(self, org_id: UUID, skip: int = 0, limit: int = 100) -> List[Note]:
        return await self.uow.notes.list(organization_id=org_id, skip=skip, limit=limit)

    async def list_notes_by_client(self, org_id: UUID, client_id: UUID, skip: int = 0, limit: int = 100) -> List[Note]:
        return await self.uow.notes.list(organization_id=org_id, skip=skip, limit=limit, filters={"client_id": client_id})

    async def list_notes_by_deal(self, org_id: UUID, deal_id: UUID, skip: int = 0, limit: int = 100) -> List[Note]:
        return await self.uow.notes.list(organization_id=org_id, skip=skip, limit=limit, filters={"deal_id": deal_id})

    async def list_notes_by_task(self, org_id: UUID, task_id: UUID, skip: int = 0, limit: int = 100) -> List[Note]:
        return await self.uow.notes.list(organization_id=org_id, skip=skip, limit=limit, filters={"task_id": task_id})

    async def update_note(self, org_id: UUID, note_id: UUID, data: NoteUpdate) -> Note:
        note = await self.get_note(org_id, note_id)
        update_dict = data.model_dump(exclude_unset=True)
        return await self.uow.notes.update(note, update_dict)

    async def delete_note(self, org_id: UUID, note_id: UUID) -> None:
        note = await self.get_note(org_id, note_id)
        await self.uow.notes.delete(note)
