from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_uow, get_current_user, get_current_organization
from app.db.uow import UnitOfWork
from app.models.user import User
from app.models.organization import Organization
from app.schemas.deal import DealCreate, DealUpdate, DealResponse
from app.services.deal import DealService

router = APIRouter(prefix="/deals", tags=["deals"])

@router.post("/", response_model=DealResponse, status_code=status.HTTP_201_CREATED)
async def create_deal(
    data: DealCreate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = DealService(uow)
    deal = await service.create_deal(current_org.id, data)
    return deal

@router.get("/{deal_id}", response_model=DealResponse)
async def get_deal(
    deal_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = DealService(uow)
    deal = await service.get_deal(current_org.id, deal_id)
    return deal

@router.get("/", response_model=list[DealResponse])
async def list_deals(
    skip: int = 0,
    limit: int = 100,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = DealService(uow)
    deals = await service.list_deals(current_org.id, skip, limit)
    return deals

@router.put("/{deal_id}", response_model=DealResponse)
async def update_deal(
    deal_id: UUID,
    data: DealUpdate,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = DealService(uow)
    deal = await service.update_deal(current_org.id, deal_id, data)
    return deal

@router.delete("/{deal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deal(
    deal_id: UUID,
    current_org: Organization = Depends(get_current_organization),
    uow: UnitOfWork = Depends(get_uow),
    current_user: User = Depends(get_current_user),
):
    service = DealService(uow)
    await service.delete_deal(current_org.id, deal_id)