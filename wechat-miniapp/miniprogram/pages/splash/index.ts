import { ensureGuestSession } from "../../services/guest";
import { ApiError } from "../../services/request";
import { getPetDetail } from "../../services/pet";
import { ROUTES, reLaunch } from "../../utils/router";
import { getErrorMessage } from "../../utils/feedback";
import { getCurrentPetId, setCurrentPetId } from "../../utils/storage";

Page({
  data: {
    loadingText: "正在初始化游客身份...",
    errorText: "",
  },

  onLoad() {
    this.bootstrapAndRoute();
  },

  async retryBootstrap() {
    this.setData({ errorText: "", loadingText: "正在重新尝试..." });
    await this.bootstrapAndRoute();
  },

  async bootstrapAndRoute() {
    try {
      await ensureGuestSession();
      this.setData({ loadingText: "正在检查宠物状态..." });

      const cachedPetId = getCurrentPetId();
      const detail = await getPetDetail(cachedPetId || undefined);
      setCurrentPetId(detail.petId);
      reLaunch(`${ROUTES.petHome}?petId=${detail.petId}`);
    } catch (err) {
      const error = err as ApiError;
      if (error.code === 404) {
        reLaunch(ROUTES.upload);
        return;
      }
      this.setData({
        errorText: getErrorMessage(error, "初始化失败，请稍后重试"),
        loadingText: "初始化失败",
      });
    }
  },
});
