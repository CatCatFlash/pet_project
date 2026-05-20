import { generatePet, getGenerateResult } from "../../services/pet";
import { getErrorMessage, showErrorToast } from "../../utils/feedback";
import { mapGenerateStatus, mapPetType } from "../../utils/i18n";
import { redirectTo, ROUTES } from "../../utils/router";

const POLLING_INTERVAL_MS = 2000;
const MAX_POLLING_TIMES = 30;

let pollingTimer: number | null = null;

Page({
  data: {
    mediaId: 0,
    petType: "cat",
    petTypeText: "猫咪",
    taskId: 0,
    previewImageUrl: "",
    status: "idle" as "idle" | "pending" | "processing" | "success" | "failed",
    statusText: "未开始",
    loading: false,
    errorText: "",
    pollingCount: 0,
  },

  onLoad(query: Record<string, string>) {
    const mediaId = Number(query.mediaId || 0);
    const petType = query.petType || "cat";
    this.setData({ mediaId, petType, petTypeText: mapPetType(petType) });

    if (!mediaId) {
      this.setData({ errorText: "缺少素材编号，无法开始生成", status: "failed", statusText: "失败" });
      return;
    }
    this.startGenerate();
  },

  onUnload() {
    this.stopPolling();
  },

  stopPolling() {
    if (pollingTimer) {
      clearInterval(pollingTimer);
      pollingTimer = null;
    }
  },

  async startGenerate() {
    if (this.data.loading || !this.data.mediaId) {
      return;
    }
    this.setData({
      loading: true,
      errorText: "",
      status: "pending",
      statusText: mapGenerateStatus("pending"),
      pollingCount: 0,
    });

    try {
      const data = await generatePet(this.data.mediaId, this.data.petType, "mvp generation");
      this.setData({
        taskId: data.taskId,
        previewImageUrl: data.previewImageUrl || "",
        status: data.status as any,
        statusText: mapGenerateStatus(data.status),
      });
      this.startPolling(data.taskId);
    } catch (err) {
      const message = getErrorMessage(err, "创建生成任务失败，请稍后重试");
      this.setData({
        loading: false,
        status: "failed",
        statusText: mapGenerateStatus("failed"),
        errorText: message,
      });
      showErrorToast(message);
    }
  },

  startPolling(taskId: number) {
    this.stopPolling();
    pollingTimer = setInterval(async () => {
      const nextCount = this.data.pollingCount + 1;
      this.setData({ pollingCount: nextCount });

      if (nextCount > MAX_POLLING_TIMES) {
        this.stopPolling();
        this.setData({
          loading: false,
          status: "failed",
          statusText: mapGenerateStatus("failed"),
          errorText: "生成超时，请重试",
        });
        return;
      }

      try {
        const result = await getGenerateResult(taskId);
        this.setData({
          status: result.status,
          statusText: mapGenerateStatus(result.status),
          previewImageUrl: result.previewImageUrl || "",
        });

        if (result.status === "processing" || result.status === "pending") {
          return;
        }

        if (result.status === "failed") {
          this.stopPolling();
          this.setData({
            loading: false,
            statusText: mapGenerateStatus("failed"),
            errorText: "生成失败，请返回重试",
          });
          return;
        }

        if (result.status === "success") {
          this.stopPolling();
          this.setData({ loading: false });
          const preview = encodeURIComponent(result.previewImageUrl || "");
          redirectTo(
            `${ROUTES.naming}?taskId=${taskId}&petType=${this.data.petType}&previewImageUrl=${preview}`
          );
        }
      } catch (err) {
        const message = getErrorMessage(err, "轮询生成结果失败");
        this.stopPolling();
        this.setData({
          loading: false,
          status: "failed",
          statusText: mapGenerateStatus("failed"),
          errorText: message,
        });
        showErrorToast(message);
      }
    }, POLLING_INTERVAL_MS) as unknown as number;
  },

  retryGenerate() {
    if (this.data.loading) {
      return;
    }
    this.stopPolling();
    this.setData({
      taskId: 0,
      previewImageUrl: "",
      status: "idle",
      statusText: mapGenerateStatus("idle"),
      errorText: "",
    });
    this.startGenerate();
  },
});
