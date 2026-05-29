from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_uow, get_current_user, get_current_organization
from app.db.uow import UnitOfWork
from app.models.user import User
from app.models.organization import Organization
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.services.task import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    data: TaskCreate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(uow)
    task = await service.create_task(current_org.id, data)
    return task

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(uow)
    task = await service.get_task(current_org.id, task_id)
    return task

@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(uow)
    tasks = await service.list_tasks(current_org.id, skip, limit)
    return tasks

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    data: TaskUpdate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(uow)
    task = await service.update_task(current_org.id, task_id, data)
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = TaskService(uow)
    await service.delete_task(current_org.id, task_id)