from uuid import UUID
from typing import List, Optional
from app.core.exceptions import NotFoundException
from app.db.uow import UnitOfWork
from app.models import Task
from app.schemas.task import TaskCreate, TaskUpdate

class TaskService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_task(self, org_id: UUID, data: TaskCreate) -> Task:
        return await self.uow.tasks.create(data.model_dump(), organization_id=org_id)

    async def get_task(self, org_id: UUID, task_id: UUID) -> Task:
        task = await self.uow.tasks.get_by_id(task_id, organization_id=org_id)
        if not task:
            raise NotFoundException("Task not found")
        return task

    async def list_tasks(self, org_id: UUID, skip: int = 0, limit: int = 100) -> List[Task]:
        return await self.uow.tasks.list(organization_id=org_id, skip=skip, limit=limit)

    async def update_task(self, org_id: UUID, task_id: UUID, data: TaskUpdate) -> Task:
        task = await self.get_task(org_id, task_id)
        update_dict = data.model_dump(exclude_unset=True)
        return await self.uow.tasks.update(task, update_dict)

    async def delete_task(self, org_id: UUID, task_id: UUID) -> None:
        task = await self.get_task(org_id, task_id)
        await self.uow.tasks.delete(task)