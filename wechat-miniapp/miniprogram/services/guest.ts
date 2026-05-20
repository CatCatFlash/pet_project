import { request } from "./request";
import { getGuestId, setGuestId } from "../utils/storage";

interface SessionInitData {
  userId: number;
  guestId: string;
  userType: string;
  hasPet: boolean;
}

function generateGuestId(): string {
  return `guest_wx_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
}

export async function ensureGuestSession(force = false): Promise<string> {
  const cached = getGuestId();
  const candidateGuestId = !force && cached ? cached : generateGuestId();
  const data = await request<SessionInitData>({
    url: "/api/v1/session/init",
    method: "POST",
    data: { guestId: candidateGuestId },
    withGuestHeader: false,
  });
  const finalGuestId = data.guestId || candidateGuestId;
  setGuestId(finalGuestId);
  return finalGuestId;
}
