const ERROR_TEXT_MAP: Record<string, string> = {
  "request:fail": "网络请求失败，请检查网络或服务地址。",
  "Missing petId": "缺少宠物信息，请先创建宠物。",
  "Load history failed": "加载对话记录失败，请稍后重试。",
  "Send failed": "发送失败，请稍后重试。",
  "Interaction failed": "互动失败，请稍后重试。",
  "Start adventure failed": "发起冒险失败，请稍后重试。",
  "Query adventure result failed": "查询冒险结果失败，请稍后重试。",
  "Initialization failed": "初始化失败，请稍后重试。",
};

function mapErrorText(text: string, fallback: string): string {
  const direct = ERROR_TEXT_MAP[text];
  if (direct) {
    return direct;
  }
  if (text.includes("request:fail")) {
    return ERROR_TEXT_MAP["request:fail"];
  }
  return text || fallback;
}

export function getErrorMessage(err: unknown, fallback = "请求失败，请稍后重试"): string {
  if (err && typeof err === "object" && "message" in err) {
    const msg = (err as { message?: unknown }).message;
    if (typeof msg === "string" && msg.trim()) {
      return mapErrorText(msg.trim(), fallback);
    }
  }
  return fallback;
}

export function showErrorToast(message: string): void {
  wx.showToast({
    title: message || "请求失败，请稍后重试",
    icon: "none",
  });
}
