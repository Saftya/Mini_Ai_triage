"""ORM models."""
from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class Incident(Base):
    """A single triaged incident."""

    __tablename__ = "incidents"

    id: Mapped[int] = mapped_column(primary_key=True)
    message: Mapped[str] = mapped_column(Text)
    service: Mapped[str] = mapped_column(String(64))
    category: Mapped[str] = mapped_column(String(64))
    severity: Mapped[str] = mapped_column(String(32))
    probable_cause: Mapped[str] = mapped_column(Text)
    recommended_action: Mapped[str] = mapped_column(Text)
    route: Mapped[str] = mapped_column(String(64))
    source: Mapped[str] = mapped_column(String(32))
    raw_llm_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # TODO(student, Extension 7: MinIO Storage):
    #   add an `attachment_url` column here AND create a new Alembic migration.
    # attachment_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    # TODO(student, Extension 9: Human Review Queue):
    #   add `needs_human_review` and `score` columns + a new migration.
    # needs_human_review: Mapped[bool] = mapped_column(Boolean, default=False)
    # score: Mapped[float | None] = mapped_column(Float, nullable=True)
