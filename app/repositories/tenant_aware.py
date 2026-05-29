from typing import Any, Dict, List, Optional, Type
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base
from app.repositories.base import BaseRepository, ModelType

class TenantAwareRepository(BaseRepository[ModelType]):
    """Repository for models that have an `organization_id` column."""

    def __init__(self, model: Type[ModelType], session: AsyncSession):
        super().__init__(model, session)

    async def get_by_id(self, id: Any, organization_id: UUID) -> Optional[ModelType]:
        stmt = select(self.model).where(
            self.model.id == id,
            self.model.organization_id == organization_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[ModelType]:
        stmt = select(self.model).where(
            self.model.organization_id == organization_id
        ).offset(skip).limit(limit)
        if filters:
            stmt = stmt.filter_by(**filters)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create(self, obj_in: dict, organization_id: UUID) -> ModelType:
        """Create a new record, automatically setting organization_id."""
        obj_in["organization_id"] = organization_id
        return await super().create(obj_in)