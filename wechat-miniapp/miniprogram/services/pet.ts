import { request } from "./request";

export interface ValidateMediaData {
  mediaId: number;
  detectedPet: boolean;
  petType: string;
  qualityScore: number;
  valid: boolean;
  tips: string[];
}

export interface GenerateData {
  taskId: number;
  status: string;
  previewImageUrl: string;
}

export interface GenerateResultData {
  taskId: number;
  status: "pending" | "processing" | "success" | "failed";
  previewImageUrl: string;
  generatedImageUrl?: string;
}

export interface CreatePetData {
  petId: number;
  petName: string;
  petType: string;
  generatedImageUrl?: string;
}

export interface PetDetailData {
  petId: number;
  petName: string;
  petType: string;
  generatedImageUrl?: string;
  intimacy: number;
  mood: number;
  condition: number;
  relationshipStage: string;
  moodStage: string;
  conditionStage: string;
  welcomeMessage: string;
  displayText: string;
}

export function validateMedia(mediaId: number): Promise<ValidateMediaData> {
  return request<ValidateMediaData>({
    url: "/api/v1/pet/validate",
    method: "POST",
    data: { mediaId },
  });
}

export function generatePet(mediaId: number, petType = "cat", prompt = ""): Promise<GenerateData> {
  return request<GenerateData>({
    url: "/api/v1/pet/generate",
    method: "POST",
    data: { mediaId, petType, prompt },
  });
}

export function getGenerateResult(taskId: number): Promise<GenerateResultData> {
  return request<GenerateResultData>({
    url: `/api/v1/pet/generate/result?taskId=${taskId}`,
    method: "GET",
  });
}

export function createPet(taskId: number, petName: string, petType = "cat"): Promise<CreatePetData> {
  return request<CreatePetData>({
    url: "/api/v1/pet/create",
    method: "POST",
    data: { taskId, petName, petType },
  });
}

export function getPetDetail(petId?: number): Promise<PetDetailData> {
  const suffix = petId ? `?petId=${petId}` : "";
  return request<PetDetailData>({
    url: `/api/v1/pet/detail${suffix}`,
    method: "GET",
  });
}

export function getPetState(petId?: number): Promise<PetDetailData> {
  const suffix = petId ? `?petId=${petId}` : "";
  return request<PetDetailData>({
    url: `/api/v1/pet/state${suffix}`,
    method: "GET",
  });
}
