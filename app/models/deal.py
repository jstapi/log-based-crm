import uuid
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from sqlalchemy import String, DateTime, ForeignKey, Numeric, ForeignKeyConstraint, UniqueConstraint
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from sqlalchemy.sql import func
from typing import List, Optional

class DealStage(str, Enum):
    NEW = "new"
    CONTACT = "contact"
    PROPOSAL = "proposal"
    WON = "won"
    LOST = "lost"


class Deal(Base):
    __tablename__ = "deals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    value: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    stage: Mapped[DealStage] = mapped_column(SAEnum(DealStage, native_enum=True), nullable=False, default=DealStage.NEW)
    client_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)

    __table_args__ = (
        ForeignKeyConstraint(["client_id", "organization_id"], ["clients.id", "clients.organization_id"], ondelete="SET NULL"),
        UniqueConstraint("id", "organization_id", name="uq_deals_id_org"),
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    organization: Mapped["Organization"] = relationship(back_populates="deals")
    client: Mapped[Optional["Client"]] = relationship(back_populates="deals")
    tasks: Mapped[List["Task"]] = relationship(back_populates="deal", cascade="all, delete-orphan")
    activities: Mapped[List["Activity"]] = relationship(back_populates="deal", cascade="all, delete-orphan")
    notes: Mapped[List["Note"]] = relationship(back_populates="deal", cascade="all, delete-orphan")