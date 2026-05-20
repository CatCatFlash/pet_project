import random

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.interaction_log import InteractionLog
from app.models.pet import Pet
from app.models.user import User
from app.schemas.pet_interaction import InteractionReaction, PetInteractionData
from app.services.pet_state_service import apply_interaction_state

INTERACTION_TYPES = {"pet", "feed", "drink"}

REACTION_TEMPLATES: dict[str, list[dict[str, str]]] = {
    "pet": [
        {"animation": "head-rub", "emotion": "happy", "message": "Petting feels nice."},
        {"animation": "tail-wag", "emotion": "excited", "message": "More petting, please."},
        {"animation": "purr", "emotion": "relaxed", "message": "That was very soothing."},
    ],
    "feed": [
        {"animation": "eat-fast", "emotion": "satisfied", "message": "Yummy, I am full now."},
        {"animation": "bite-happy", "emotion": "happy", "message": "This meal is great."},
        {"animation": "lick-lips", "emotion": "content", "message": "Thanks for the food."},
    ],
    "drink": [
        {"animation": "sip", "emotion": "calm", "message": "Refreshing water."},
        {"animation": "drink-fast", "emotion": "relieved", "message": "I needed that."},
        {"animation": "stretch", "emotion": "comfort", "message": "I feel better now."},
    ],
}


def _pick_reaction(interaction_type: str) -> InteractionReaction:
    template = random.choice(REACTION_TEMPLATES[interaction_type])
    return InteractionReaction(**template)


def _get_target_pet(user_id: int, db: Session, pet_id: int | None = None) -> Pet:
    if pet_id is not None:
        pet = db.scalar(select(Pet).where(Pet.id == pet_id, Pet.user_id == user_id))
        if pet is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found.")
        return pet

    pet = db.scalar(select(Pet).where(Pet.user_id == user_id).order_by(Pet.id.desc()))
    if pet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No pet found for current user.")
    return pet


def interact_pet(
    interaction_type: str,
    current_user: User,
    db: Session,
    pet_id: int | None = None,
) -> PetInteractionData:
    if interaction_type not in INTERACTION_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported interaction type.")

    pet = _get_target_pet(current_user.id, db, pet_id)
    state_update, derived_state = apply_interaction_state(pet, interaction_type)
    reaction = _pick_reaction(interaction_type)

    log = InteractionLog(
        user_id=current_user.id,
        pet_id=pet.id,
        interaction_type=interaction_type,
        content=reaction.message,
        meta_json={
            "reaction": reaction.model_dump(),
            "stateUpdate": state_update.model_dump(by_alias=True),
            "derivedState": derived_state.model_dump(by_alias=True),
        },
    )
    db.add(pet)
    db.add(log)
    db.commit()

    return PetInteractionData(
        interactionType=interaction_type,
        reaction=reaction,
        stateUpdate=state_update,
        derivedState=derived_state,
    )
