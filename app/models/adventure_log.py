from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, IDPrimaryKeyMixin, TimestampMixin


class AdventureLog(Base, IDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "adventure_log"

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pet.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    score: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
    occurred_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

