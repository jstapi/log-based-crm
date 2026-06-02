from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_uow, get_current_user, get_current_organization
from app.db.uow import UnitOfWork
from app.models.user import User
from app.models.organization import Organization
from app.schemas.note import NoteCreate, NoteUpdate, NoteResponse
from app.services.note import NoteService

router = APIRouter(prefix="/notes", tags=["notes"])

@router.post("/", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    data: NoteCreate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    note = await service.create_note(current_org.id, data)
    return note


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    note = await service.get_note(current_org.id, note_id)
    return note


@router.get("/", response_model=list[NoteResponse])
async def list_notes(
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    notes = await service.list_notes(current_org.id, skip, limit)
    return notes


@router.get("/by_client/{client_id}", response_model=list[NoteResponse])
async def list_notes_by_client(
    client_id: UUID,
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    notes = await service.list_notes_by_client(current_org.id, client_id, skip, limit)
    return notes


@router.get("/by_deal/{deal_id}", response_model=list[NoteResponse])
async def list_notes_by_deal(
    deal_id: UUID,
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    notes = await service.list_notes_by_deal(current_org.id, deal_id, skip, limit)
    return notes


@router.get("/by_task/{task_id}", response_model=list[NoteResponse])
async def list_notes_by_task(
    task_id: UUID,
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    notes = await service.list_notes_by_task(current_org.id, task_id, skip, limit)
    return notes


@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: UUID,
    data: NoteUpdate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    note = await service.update_note(current_org.id, note_id, data)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = NoteService(uow)
    await service.delete_note(current_org.id, note_id)
