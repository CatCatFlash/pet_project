import { request } from "./request";

export type AdventureStatus = "running" | "success" | "failed";

export interface AdventureStateUpdate {
  intimacyDelta: number;
  moodDelta: number;
  conditionDelta: number;
}

export interface AdventureResultData {
  adventureId: number;
  status: AdventureStatus;
  resultType?: string;
  message?: string;
  resultMessage?: string;
  rewardPayload?: Record<string, unknown> | null;
  startAt?: string;
  endAt?: string;
  finishAt?: string;
  finishedAt?: string;
  etaSeconds?: number;
  stateUpdate?: AdventureStateUpdate;
}

export interface AdventureStartData {
  adventureId: number;
  status: AdventureStatus;
  startAt?: string;
  endAt?: string;
  finishAt?: string;
  etaSeconds?: number;
}

export function startAdventure(
  petId?: number,
  durationSeconds = 8
): Promise<AdventureStartData> {
  return request<AdventureStartData>({
    url: "/api/v1/pet/interact/adventure/start",
    method: "POST",
    data: { petId, durationSeconds },
  });
}

export function getAdventureResult(adventureId?: number): Promise<AdventureResultData> {
  const suffix = adventureId ? `?adventureId=${adventureId}` : "";
  return request<AdventureResultData>({
    url: `/api/v1/pet/interact/adventure/result${suffix}`,
    method: "GET",
  });
}
