import uuid
from datetime import datetime, timezone
from typing import List

from sqlalchemy import String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    plan: Mapped[str] = mapped_column(String(48), nullable=False, default="free")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    members = relationship("OrganizationMember", back_populates="organization", cascade="all, delete-orphan")
    roles = relationship("Role", back_populates="organization", cascade="all, delete-orphan")

    clients: Mapped[List["Client"]] = relationship(back_populates="organization", cascade="all, delete-orphan")
    deals: Mapped[List["Deal"]] = relationship(back_populates="organization", cascade="all, delete-orphan")
    tasks: Mapped[List["Task"]] = relationship(back_populates="organization", cascade="all, delete-orphan")
    notes: Mapped[List["Note"]] = relationship(back_populates="organization", cascade="all, delete-orphan")
    activities: Mapped[List["Activity"]] = relationship(back_populates="organization", cascade="save-update, merge")
    invites: Mapped[List["Invite"]] = relationship(back_populates="organization", cascade="all, delete-orphan")