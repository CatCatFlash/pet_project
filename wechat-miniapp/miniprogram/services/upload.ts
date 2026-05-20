import { getBaseUrl } from "./config";
import { ApiError, ApiResponse } from "./request";
import { getGuestId, getToken } from "../utils/storage";

export interface UploadData {
  mediaId: number;
  mediaType: string;
  mediaUrl: string;
}

function buildHeaders(): Record<string, string> {
  const headers: Record<string, string> = {};

  const guestId = getGuestId();
  if (guestId) {
    headers["X-Guest-Id"] = guestId;
  }

  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  return headers;
}

export function uploadPetFile(filePath: string): Promise<UploadData> {
  return new Promise((resolve, reject) => {
    wx.uploadFile({
      url: `${getBaseUrl()}/api/v1/pet/upload`,
      filePath,
      name: "file",
      header: buildHeaders(),
      success(res) {
        if (res.statusCode < 200 || res.statusCode >= 300) {
          reject(new ApiError(res.statusCode, "Upload failed"));
          return;
        }

        let payload: ApiResponse<UploadData>;
        try {
          payload = JSON.parse(res.data) as ApiResponse<UploadData>;
        } catch (_err) {
          reject(new ApiError(-1, "Upload response parse failed"));
          return;
        }

        if (payload.code !== 0) {
          reject(new ApiError(payload.code, payload.message, payload.data));
          return;
        }

        resolve(payload.data);
      },
      fail(err) {
        reject(new ApiError(-1, err.errMsg || "Upload network error"));
      },
    });
  });
}
