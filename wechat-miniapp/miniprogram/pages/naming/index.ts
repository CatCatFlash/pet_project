import { createPet } from "../../services/pet";
import { getErrorMessage, showErrorToast } from "../../utils/feedback";
import { reLaunch, ROUTES } from "../../utils/router";
import { setCurrentPetId } from "../../utils/storage";

Page({
  data: {
    taskId: 0,
    petType: "cat",
    previewImageUrl: "",
    petName: "",
    submitting: false,
    errorText: "",
  },

  onLoad(query: Record<string, string>) {
    this.setData({
      taskId: Number(query.taskId || 0),
      petType: query.petType || "cat",
      previewImageUrl: decodeURIComponent(query.previewImageUrl || ""),
      petName: "团子",
    });
  },

  onNameInput(e: any) {
    this.setData({ petName: (e.detail.value || "").trim() });
  },

  async submitCreate() {
    if (this.data.submitting) {
      return;
    }

    if (!this.data.taskId || !this.data.petName) {
      this.setData({ errorText: "请输入宠物名字" });
      showErrorToast("请输入宠物名字");
      return;
    }

    this.setData({ submitting: true, errorText: "" });
    try {
      const data = await createPet(this.data.taskId, this.data.petName, this.data.petType);
      setCurrentPetId(data.petId);
      reLaunch(`${ROUTES.petHome}?petId=${data.petId}`);
    } catch (err) {
      const message = getErrorMessage(err, "创建宠物失败，请稍后重试");
      this.setData({
        errorText: message,
      });
      showErrorToast(message);
    } finally {
      this.setData({ submitting: false });
    }
  },
});
