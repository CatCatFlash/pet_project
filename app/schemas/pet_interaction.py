from pydantic import BaseModel, ConfigDict, Field


class PetInteractRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    pet_id: int | None = Field(default=None, alias="petId")


class InteractionReaction(BaseModel):
    animation: str
    emotion: str
    message: str


class InteractionStateUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    intimacy_delta: int = Field(alias="intimacyDelta")
    mood_delta: int = Field(alias="moodDelta")
    condition_delta: int = Field(alias="conditionDelta")


class InteractionDerivedState(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    intimacy: int
    mood: int
    condition: int
    relationship_stage: str = Field(alias="relationshipStage")
    mood_stage: str = Field(alias="moodStage")
    condition_stage: str = Field(alias="conditionStage")


class PetInteractionData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    interaction_type: str = Field(alias="interactionType")
    reaction: InteractionReaction
    state_update: InteractionStateUpdate = Field(alias="stateUpdate")
    derived_state: InteractionDerivedState = Field(alias="derivedState")
