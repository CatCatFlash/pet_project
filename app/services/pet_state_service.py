from app.models.pet import Pet
from app.schemas.pet_home import PetHomeData
from app.schemas.pet_interaction import InteractionDerivedState, InteractionStateUpdate

INTERACTION_DELTAS: dict[str, dict[str, int]] = {
    "pet": {"intimacy": 3, "mood": 8, "condition": 0},
    "feed": {"intimacy": 5, "mood": 6, "condition": 10},
    "drink": {"intimacy": 0, "mood": 3, "condition": 7},
}


def clamp_state_value(value: int) -> int:
    return max(0, min(100, value))


def map_relationship_stage(intimacy: int) -> str:
    if intimacy < 20:
        return "new"
    if intimacy < 50:
        return "familiar"
    if intimacy < 80:
        return "close"
    return "bonded"


def map_mood_stage(mood: int) -> str:
    if mood < 30:
        return "low"
    if mood < 70:
        return "normal"
    return "happy"


def map_condition_stage(condition: int) -> str:
    if condition < 30:
        return "weak"
    if condition < 70:
        return "stable"
    return "energetic"


def build_welcome_message(pet_name: str, relationship_stage: str) -> str:
    mapping = {
        "new": f"你好呀，我是{pet_name}，很高兴认识你。",
        "familiar": f"{pet_name}一直在等你回来。",
        "close": f"{pet_name}今天看到你很开心。",
        "bonded": f"{pet_name}很信任你，想一直陪在你身边。",
    }
    return mapping.get(relationship_stage, f"{pet_name}正在等你回来。")


def build_display_text(pet_type: str, mood_stage: str, condition_stage: str) -> str:
    pet_type_text = {
        "cat": "小猫",
        "dog": "小狗",
    }.get(pet_type, "宠物")
    mood_text = {
        "low": "有点低落",
        "normal": "心情平稳",
        "happy": "很开心",
    }.get(mood_stage, "心情平稳")
    condition_text = {
        "weak": "精力偏低",
        "stable": "状态不错",
        "energetic": "精力充沛",
    }.get(condition_stage, "状态不错")
    return f"{pet_type_text}今天{mood_text}，{condition_text}。"


def derive_state(intimacy: int, mood: int, condition: int) -> InteractionDerivedState:
    return InteractionDerivedState(
        intimacy=intimacy,
        mood=mood,
        condition=condition,
        relationshipStage=map_relationship_stage(intimacy),
        moodStage=map_mood_stage(mood),
        conditionStage=map_condition_stage(condition),
    )


def apply_interaction_state(
    pet: Pet,
    interaction_type: str,
) -> tuple[InteractionStateUpdate, InteractionDerivedState]:
    if interaction_type not in INTERACTION_DELTAS:
        raise ValueError(f"Unsupported interaction type: {interaction_type}")

    delta = INTERACTION_DELTAS[interaction_type]
    before_intimacy = pet.intimacy
    before_mood = pet.mood
    before_condition = pet.condition

    pet.intimacy = clamp_state_value(before_intimacy + delta["intimacy"])
    pet.mood = clamp_state_value(before_mood + delta["mood"])
    pet.condition = clamp_state_value(before_condition + delta["condition"])

    state_update = InteractionStateUpdate(
        intimacyDelta=pet.intimacy - before_intimacy,
        moodDelta=pet.mood - before_mood,
        conditionDelta=pet.condition - before_condition,
    )
    derived_state = derive_state(pet.intimacy, pet.mood, pet.condition)
    return state_update, derived_state


def build_pet_home_data(pet: Pet, generated_image_url: str | None) -> PetHomeData:
    derived_state = derive_state(pet.intimacy, pet.mood, pet.condition)
    return PetHomeData(
        petId=pet.id,
        petName=pet.name,
        petType=pet.species,
        generatedImageUrl=generated_image_url,
        intimacy=pet.intimacy,
        mood=pet.mood,
        condition=pet.condition,
        relationshipStage=derived_state.relationship_stage,
        moodStage=derived_state.mood_stage,
        conditionStage=derived_state.condition_stage,
        welcomeMessage=build_welcome_message(pet.name, derived_state.relationship_stage),
        displayText=build_display_text(pet.species, derived_state.mood_stage, derived_state.condition_stage),
    )
