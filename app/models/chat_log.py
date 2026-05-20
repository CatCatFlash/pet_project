from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, IDPrimaryKeyMixin, TimestampMixin


class ChatLog(Base, IDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "chat_log"

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pet.id"), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    token_count: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")

