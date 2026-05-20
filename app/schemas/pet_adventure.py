from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.pet_interaction import InteractionDerivedState, InteractionStateUpdate


class AdventureStartRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    pet_id: int | None = Field(default=None, alias="petId")
    duration_seconds: int = Field(default=8, alias="durationSeconds", ge=5, le=600)


class AdventureStartData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    adventure_id: int = Field(alias="adventureId")
    status: str
    start_at: datetime = Field(alias="startAt")
    end_at: datetime = Field(alias="endAt")
    countdown_seconds: int = Field(alias="countdownSeconds")


class AdventureResultData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    adventure_id: int = Field(alias="adventureId")
    status: str
    result_type: str | None = Field(default=None, alias="resultType")
    message: str | None = None
    start_at: datetime = Field(alias="startAt")
    end_at: datetime = Field(alias="endAt")
    finished_at: datetime | None = Field(default=None, alias="finishedAt")
    eta_seconds: int = Field(alias="etaSeconds")
    state_update: InteractionStateUpdate | None = Field(default=None, alias="stateUpdate")
    derived_state: InteractionDerivedState | None = Field(default=None, alias="derivedState")
