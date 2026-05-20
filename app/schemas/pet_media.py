from pydantic import BaseModel, ConfigDict, Field


class PetUploadData(BaseModel):
    media_id: int = Field(alias="mediaId")
    media_type: str = Field(alias="mediaType")
    media_url: str = Field(alias="mediaUrl")

    model_config = ConfigDict(populate_by_name=True)


class PetValidateRequest(BaseModel):
    media_id: int = Field(alias="mediaId")

    model_config = ConfigDict(populate_by_name=True)


class PetValidateData(BaseModel):
    media_id: int = Field(alias="mediaId")
    detected_pet: bool = Field(alias="detectedPet")
    pet_type: str = Field(alias="petType")
    quality_score: int = Field(alias="qualityScore")
    valid: bool
    tips: list[str]

    model_config = ConfigDict(populate_by_name=True)

