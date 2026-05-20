from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, IDPrimaryKeyMixin, TimestampMixin


class Pet(Base, IDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "pet"

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    species: Mapped[str] = mapped_column(String(32), nullable=False, default="cat", server_default="cat")
    gender: Mapped[str | None] = mapped_column(String(16), nullable=True)
    birthday: Mapped[date | None] = mapped_column(nullable=True)
    intimacy: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
    mood: Mapped[int] = mapped_column(nullable=False, default=50, server_default="50")
    condition: Mapped[int] = mapped_column(nullable=False, default=100, server_default="100")

