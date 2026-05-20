import { ValidateMediaData, validateMedia } from "../../services/pet";
import { uploadPetFile } from "../../services/upload";
import { getErrorMessage, showErrorToast } from "../../utils/feedback";
import { mapPetType, mapValidationTip } from "../../utils/i18n";
import { navigateTo, ROUTES } from "../../utils/router";

type MediaKind = "image" | "video" | "";

Page({
  data: {
    filePath: "",
    localMediaType: "" as MediaKind,
    mediaId: 0,
    uploading: false,
    validating: false,
    validForGenerate: false,
    validateResult: null as ValidateMediaData | null,
    validatePetTypeText: "",
    validateTipsText: [] as string[],
    errorText: "",
  },

  chooseFile() {
    if (this.data.uploading || this.data.validating) {
      return;
    }

    wx.chooseMedia({
      count: 1,
      mediaType: ["image", "video"],
      success: (res) => {
        const file = res.tempFiles?.[0];
        if (!file || !file.tempFilePath) {
          showErrorToast("选择文件失败，请重试");
          return;
        }
        this.setData({
          filePath: file.tempFilePath,
          localMediaType: (file.fileType as MediaKind) || "",
          mediaId: 0,
          validateResult: null,
          validatePetTypeText: "",
          validateTipsText: [],
          validForGenerate: false,
          errorText: "",
        });
      },
      fail: () => {
        showErrorToast("你已取消选择");
      },
    });
  },

  async uploadAndValidate() {
    if (!this.data.filePath) {
      showErrorToast("请先选择图片或视频");
      return;
    }
    if (this.data.uploading || this.data.validating) {
      return;
    }

    this.setData({ uploading: true, validating: false, errorText: "" });
    try {
      const uploadData = await uploadPetFile(this.data.filePath);
      this.setData({ mediaId: uploadData.mediaId, uploading: false, validating: true });

      const result = await validateMedia(uploadData.mediaId);
      this.setData({
        validating: false,
        validateResult: result,
        validatePetTypeText: mapPetType(result.petType),
        validateTipsText: (result.tips || []).map((tip) => mapValidationTip(tip)),
        validForGenerate: !!result.valid,
      });

      if (!result.valid) {
        this.setData({
          errorText: "校验未通过，请上传更清晰的猫狗素材",
        });
      }
    } catch (err) {
      const message = getErrorMessage(err, "上传或校验失败，请稍后再试");
      this.setData({
        uploading: false,
        validating: false,
        validForGenerate: false,
        validatePetTypeText: "",
        validateTipsText: [],
        errorText: message,
      });
      showErrorToast(message);
    }
  },

  goGenerate() {
    if (!this.data.mediaId || !this.data.validForGenerate || !this.data.validateResult) {
      showErrorToast("请先完成校验并通过");
      return;
    }
    const petType = this.data.validateResult.petType === "dog" ? "dog" : "cat";
    navigateTo(`${ROUTES.generating}?mediaId=${this.data.mediaId}&petType=${petType}`);
  },
});
