import { getBaseUrl } from "./config";
import { getGuestId, getToken } from "../utils/storage";

export interface ApiResponse<T = unknown> {
  code: number;
  message: string;
  data: T;
}

export class ApiError extends Error {
  code: number;
  data?: unknown;

  constructor(code: number, message: string, data?: unknown) {
    super(message || "API request failed");
    this.name = "ApiError";
    this.code = code;
    this.data = data;
  }
}

interface RequestOptions {
  url: string;
  method?: WechatMiniprogram.RequestOption["method"];
  data?: Record<string, unknown> | string | ArrayBuffer;
  withGuestHeader?: boolean;
  withTokenHeader?: boolean;
}

function buildHeaders(
  withGuestHeader: boolean,
  withTokenHeader: boolean
): Record<string, string> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  if (withGuestHeader) {
    const guestId = getGuestId();
    if (guestId) {
      headers["X-Guest-Id"] = guestId;
    }
  }

  if (withTokenHeader) {
    const token = getToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  return headers;
}

export function request<T = unknown>({
  url,
  method = "GET",
  data,
  withGuestHeader = true,
  withTokenHeader = true,
}: RequestOptions): Promise<T> {
  return new Promise((resolve, reject) => {
    wx.request({
      url: `${getBaseUrl()}${url}`,
      method,
      data,
      header: buildHeaders(withGuestHeader, withTokenHeader),
      success(res) {
        const statusCode = res.statusCode;
        const payload = res.data as ApiResponse<T>;

        if (statusCode < 200 || statusCode >= 300) {
          reject(new ApiError(statusCode, payload?.message || "HTTP request failed", payload?.data));
          return;
        }

        if (!payload || typeof payload.code !== "number") {
          reject(new ApiError(-1, "Invalid response format"));
          return;
        }

        if (payload.code !== 0) {
          reject(new ApiError(payload.code, payload.message || "Business error", payload.data));
          return;
        }

        resolve(payload.data);
      },
      fail(err) {
        reject(new ApiError(-1, err.errMsg || "Network request failed"));
      },
    });
  });
}
