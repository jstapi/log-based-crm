import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, ForeignKeyConstraint
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from typing import Optional

class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    client_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    deal_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    task_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(["client_id", "organization_id"], ["clients.id", "clients.organization_id"], ondelete="CASCADE"),
        ForeignKeyConstraint(["deal_id", "organization_id"], ["deals.id", "deals.organization_id"], ondelete="CASCADE"),
        ForeignKeyConstraint(["task_id", "organization_id"], ["tasks.id", "tasks.organization_id"], ondelete="CASCADE"),
    )

    organization: Mapped["Organization"] = relationship("Organization", back_populates="activities")
    user: Mapped[Optional["User"]] = relationship("User", back_populates="activities")
    client: Mapped[Optional["Client"]] = relationship("Client", back_populates="activities")
    deal: Mapped[Optional["Deal"]] = relationship("Deal", back_populates="activities")
    task: Mapped[Optional["Task"]] = relationship("Task", back_populates="activities")