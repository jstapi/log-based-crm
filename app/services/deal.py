from uuid import UUID

from app.core.exceptions import NotFoundException
from app.db.uow import UnitOfWork
from app.services.notification import NotificationService
from app.tasks.automation import trigger_automation
from app.core.events import DealWonEvent

class DealService:
    def __init__(self, uow: UnitOfWork, notification_service: NotificationService):
        self.uow = uow
        self.notification = notification_service

    async def mark_deal_won(self, deal_id: UUID) -> None:
        deal = await self.uow.deals.get_by_id(deal_id)
        if not deal:
            raise NotFoundException("Deal not found")
        deal.stage = "won"
        await self.uow.deals.update(deal, {"stage": "won"})
        # After commit, trigger automation asynchronously
        # We use a "post-commit" hook by scheduling the task after UoW succeeds.
        # This can be done by returning events and processing them in the API layer,
        # or by using a transaction completion callback. For simplicity we push a Celery task.
        trigger_automation.delay(DealWonEvent(deal_id=deal.id).model_dump())