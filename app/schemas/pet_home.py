from pydantic import BaseModel, ConfigDict, Field


class PetHomeData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    pet_id: int = Field(alias="petId")
    pet_name: str = Field(alias="petName")
    pet_type: str = Field(alias="petType")
    generated_image_url: str | None = Field(default=None, alias="generatedImageUrl")

    intimacy: int
    mood: int
    condition: int

    relationship_stage: str = Field(alias="relationshipStage")
    mood_stage: str = Field(alias="moodStage")
    condition_stage: str = Field(alias="conditionStage")

    welcome_message: str = Field(alias="welcomeMessage")
    display_text: str = Field(alias="displayText")

