from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, IDPrimaryKeyMixin, TimestampMixin


class User(Base, IDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "user"
    __table_args__ = (
        CheckConstraint(
            "(user_type <> 'guest') OR (guest_id IS NOT NULL)",
            name="ck_user_guest_id_required_for_guest",
        ),
    )

    user_type: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
        default="guest",
        server_default="guest",
        index=True,
    )
    guest_id: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True, index=True)
    mobile: Mapped[str | None] = mapped_column(String(20), nullable=True, unique=True)
    nickname: Mapped[str | None] = mapped_column(String(64), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[int] = mapped_column(nullable=False, default=1, server_default="1")
