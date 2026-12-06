"""The two tables, written as Python classes."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Every table class inherits from this so SQLAlchemy can find them all."""


class Consent(Base):
    """Legal proof that the visitor accepted both documents and is 18+."""

    __tablename__ = "consents"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    terms_version: Mapped[str] = mapped_column(String(32))
    privacy_version: Mapped[str] = mapped_column(String(32))
    age_confirmed: Mapped[bool] = mapped_column(Boolean)
    accepted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class  AnonymousSession(Base):
    """A temporary identity whose lifetime follows presence, not a fixed date."""

    __tablename__ = "sessions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(32))
    consent_id: Mapped[UUID] = mapped_column(ForeignKey("consents.id"))
    status: Mapped[str] = mapped_column(String(16), default="active")
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # self | partner | timeout | consent_withdrawn
    end_reason: Mapped[str | None] = mapped_column(String(24), nullable=True)
