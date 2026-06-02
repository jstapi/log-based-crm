import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import DateTime, Text, ForeignKey, ForeignKeyConstraint
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class Note(Base):
    __tablename__ = "notes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    client_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    deal_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    task_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    author_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)

    __table_args__ = (
        ForeignKeyConstraint(["client_id", "organization_id"], ["clients.id", "clients.organization_id"], ondelete="CASCADE"),
        ForeignKeyConstraint(["deal_id", "organization_id"], ["deals.id", "deals.organization_id"], ondelete="CASCADE"),
        ForeignKeyConstraint(["task_id", "organization_id"], ["tasks.id", "tasks.organization_id"], ondelete="CASCADE"),
    )
    organization: Mapped["Organization"] = relationship("Organization", back_populates="notes")

    client: Mapped[Optional["Client"]] = relationship("Client", back_populates="notes")
    deal: Mapped[Optional["Deal"]] = relationship("Deal", back_populates="notes")
    task: Mapped[Optional["Task"]] = relationship("Task", back_populates="notes")
    author: Mapped[Optional["User"]] = relationship("User", back_populates="notes")