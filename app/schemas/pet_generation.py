from pydantic import BaseModel, ConfigDict, Field


class PetGenerateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    media_id: int = Field(alias="mediaId")
    pet_type: str = Field(alias="petType")
    prompt: str | None = None


class PetGenerateData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    task_id: int = Field(alias="taskId")
    status: str
    preview_image_url: str = Field(alias="previewImageUrl")


class PetGenerateResultData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    task_id: int = Field(alias="taskId")
    status: str
    preview_image_url: str = Field(alias="previewImageUrl")
    generated_image_url: str | None = Field(default=None, alias="generatedImageUrl")


class PetCreateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    task_id: int = Field(alias="taskId")
    pet_name: str = Field(alias="petName", min_length=1, max_length=64)
    pet_type: str = Field(alias="petType")


class PetCreateData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    pet_id: int = Field(alias="petId")
    pet_name: str = Field(alias="petName")
    pet_type: str = Field(alias="petType")
    generated_image_url: str | None = Field(default=None, alias="generatedImageUrl")


class PetDetailData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    pet_id: int = Field(alias="petId")
    pet_name: str = Field(alias="petName")
    pet_type: str = Field(alias="petType")
    generated_image_url: str | None = Field(default=None, alias="generatedImageUrl")

