from sqlalchemy import ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, IDPrimaryKeyMixin, TimestampMixin


class EventLog(Base, IDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "event_log"

    user_id: Mapped[int | None] = mapped_column(ForeignKey("user.id"), nullable=True, index=True)
    pet_id: Mapped[int | None] = mapped_column(ForeignKey("pet.id"), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    level: Mapped[str] = mapped_column(
        String(16), nullable=False, default="info", server_default="info"
    )

