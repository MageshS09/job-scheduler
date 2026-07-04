import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.enums import RetryStrategy
from shared.models.base import Base


class RetryPolicy(Base):
    __tablename__ = "retry_policies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy: Mapped[RetryStrategy] = mapped_column(Enum(RetryStrategy, name="retry_strategy"), nullable=False)
    base_delay_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    max_delay_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=3600)
    max_retries: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    jitter: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Queue(Base):
    __tablename__ = "queues"
    __table_args__ = (UniqueConstraint("project_id", "name", name="uq_queue_project_name"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    concurrency_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    is_paused: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    default_retry_policy_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("retry_policies.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    project: Mapped["Project"] = relationship(back_populates="queues")
    default_retry_policy: Mapped["RetryPolicy"] = relationship()
    jobs: Mapped[list["Job"]] = relationship(back_populates="queue", cascade="all, delete-orphan")
    scheduled_jobs: Mapped[list["ScheduledJob"]] = relationship(back_populates="queue", cascade="all, delete-orphan")
    dead_letter_entries: Mapped[list["DeadLetterEntry"]] = relationship(
        back_populates="queue", cascade="all, delete-orphan"
    )
