const KEY_GUEST_ID = "pet_ai_guest_id";
const KEY_TOKEN = "pet_ai_token";
const KEY_CURRENT_PET_ID = "pet_ai_current_pet_id";

export function getGuestId(): string {
  try {
    return wx.getStorageSync(KEY_GUEST_ID) || "";
  } catch (_err) {
    return "";
  }
}

export function setGuestId(guestId: string): void {
  wx.setStorageSync(KEY_GUEST_ID, guestId);
}

export function getToken(): string {
  try {
    return wx.getStorageSync(KEY_TOKEN) || "";
  } catch (_err) {
    return "";
  }
}

export function setToken(token: string): void {
  wx.setStorageSync(KEY_TOKEN, token);
}

export function clearToken(): void {
  wx.removeStorageSync(KEY_TOKEN);
}

export function getCurrentPetId(): number {
  try {
    const value = wx.getStorageSync(KEY_CURRENT_PET_ID);
    return Number(value || 0);
  } catch (_err) {
    return 0;
  }
}

export function setCurrentPetId(petId: number): void {
  wx.setStorageSync(KEY_CURRENT_PET_ID, petId);
}
