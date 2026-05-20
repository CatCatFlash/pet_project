from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PetChatRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(min_length=1, max_length=500)
    pet_id: int | None = Field(default=None, alias="petId")


class PetChatData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    chat_id: int = Field(alias="chatId")
    message: str
    reply: str
    emotion: str
    mood_impact: int = Field(alias="moodImpact")


class PetChatHistoryItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    chat_id: int = Field(alias="chatId")
    message: str
    reply: str
    emotion: str
    mood_impact: int = Field(alias="moodImpact")
    created_at: datetime = Field(alias="createdAt")


class PetChatHistoryData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    history: list[PetChatHistoryItem]
    page: int
    page_size: int = Field(alias="pageSize")
    total: int
