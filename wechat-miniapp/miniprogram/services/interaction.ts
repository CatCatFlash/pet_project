import { request } from "./request";

export type InteractionType = "pet" | "feed" | "drink";

export interface InteractionReaction {
  animation: string;
  emotion: string;
  message: string;
}

export interface InteractionStateUpdate {
  intimacyDelta: number;
  moodDelta: number;
  conditionDelta: number;
}

export interface InteractionDerivedState {
  intimacy: number;
  mood: number;
  condition: number;
  relationshipStage: string;
  moodStage: string;
  conditionStage: string;
}

export interface PetInteractionResult {
  interactionType: InteractionType;
  reaction: InteractionReaction;
  stateUpdate: InteractionStateUpdate;
  derivedState: InteractionDerivedState;
}

export function interactPet(
  type: InteractionType,
  petId?: number
): Promise<PetInteractionResult> {
  return request<PetInteractionResult>({
    url: `/api/v1/pet/interact/${type}`,
    method: "POST",
    data: petId ? { petId } : {},
  });
}
