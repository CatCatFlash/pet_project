const KEY_API_BASE_URL = "pet_ai_api_base_url";
const DEFAULT_BASE_URL = "http://127.0.0.1:8000";

function normalizeBaseUrl(url: string): string {
  return (url || "").trim().replace(/\/+$/, "");
}

export function getBaseUrl(): string {
  try {
    const custom = wx.getStorageSync(KEY_API_BASE_URL) as string;
    if (custom) {
      return normalizeBaseUrl(custom);
    }
  } catch (_err) {
    // ignore and fallback to default
  }
  return DEFAULT_BASE_URL;
}

export function setBaseUrl(url: string): void {
  wx.setStorageSync(KEY_API_BASE_URL, normalizeBaseUrl(url));
}

export function getDefaultBaseUrl(): string {
  return DEFAULT_BASE_URL;
}
