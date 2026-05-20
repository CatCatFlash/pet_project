from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, IDPrimaryKeyMixin, TimestampMixin


class PetMedia(Base, IDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "pet_media"

    pet_id: Mapped[int] = mapped_column(ForeignKey("pet.id"), nullable=False, index=True)
    media_type: Mapped[str] = mapped_column(String(32), nullable=False)
    media_url: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(
        String(32), nullable=False, default="upload", server_default="upload"
    )

