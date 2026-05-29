from typing import List
from uuid import UUID
from app.core.exceptions import NotFoundException
from app.db.uow import UnitOfWork
from app.models import Deal
from app.schemas.deal import DealCreate, DealUpdate

class DealService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_deal(self, org_id: UUID, data: DealCreate) -> Deal:
        return await self.uow.deals.create(data.model_dump(), organization_id=org_id)

    async def get_deal(self, org_id: UUID, deal_id: UUID) -> Deal:
        deal = await self.uow.deals.get_by_id(deal_id, organization_id=org_id)
        if not deal:
            raise NotFoundException("Deal not found")
        return deal

    async def list_deals(self, org_id: UUID, skip: int = 0, limit: int = 100) -> List[Deal]:
        return await self.uow.deals.list(organization_id=org_id, skip=skip, limit=limit)

    async def update_deal(self, org_id: UUID, deal_id: UUID, data: DealUpdate) -> Deal:
        deal = await self.get_deal(org_id, deal_id)
        update_dict = data.model_dump(exclude_unset=True)
        return await self.uow.deals.update(deal, update_dict)

    async def delete_deal(self, org_id: UUID, deal_id: UUID) -> None:
        deal = await self.get_deal(org_id, deal_id)
        await self.uow.deals.delete(deal)