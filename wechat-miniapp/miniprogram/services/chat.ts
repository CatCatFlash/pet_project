import { request } from "./request";

export interface ChatHistoryItem {
  chatId: number;
  message: string;
  reply: string;
  emotion: string;
  moodImpact: number;
  createdAt: string;
}

export interface ChatHistoryData {
  history: ChatHistoryItem[];
  page: number;
  pageSize: number;
  total: number;
}

export interface ChatSendData {
  chatId: number;
  message: string;
  reply: string;
  emotion: string;
  moodImpact: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "pet";
  content: string;
  emotion: string;
  createdAt: string;
}

export function getChatHistory(
  petId?: number,
  page = 1,
  pageSize = 20
): Promise<ChatHistoryData> {
  const query = `?page=${page}&pageSize=${pageSize}${petId ? `&petId=${petId}` : ""}`;
  return request<ChatHistoryData>({
    url: `/api/v1/pet/chat/history${query}`,
    method: "GET",
  });
}

export function sendChat(message: string, petId?: number): Promise<ChatSendData> {
  return request<ChatSendData>({
    url: "/api/v1/pet/chat",
    method: "POST",
    data: { message, petId },
  });
}

export function historyToMessages(history: ChatHistoryItem[]): ChatMessage[] {
  const list = [...history].reverse();
  const messages: ChatMessage[] = [];

  list.forEach((item) => {
    messages.push({
      id: `${item.chatId}-u`,
      role: "user",
      content: item.message,
      emotion: "",
      createdAt: item.createdAt,
    });
    messages.push({
      id: `${item.chatId}-p`,
      role: "pet",
      content: item.reply,
      emotion: item.emotion || "",
      createdAt: item.createdAt,
    });
  });

  return messages;
}
