from uuid import UUID

from fastapi import APIRouter, Depends
from app.api.deps import get_uow, get_current_user
from app.db.uow import UnitOfWork
from app.services.deal import DealService
from app.services.notification import NotificationService
from app.models.user import User

router = APIRouter(prefix="/deals", tags=["deals"])

@router.post("/{deal_id}/win")
async def win_deal(
    deal_id: str,
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    notification_service = NotificationService()
    deal_service = DealService(uow, notification_service)
    await deal_service.mark_deal_won(UUID(deal_id))
    await uow.commit()
    return {"status": "ok"}