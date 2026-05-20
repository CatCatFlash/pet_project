import {
  AdventureResultData,
  AdventureStatus,
  getAdventureResult,
  startAdventure,
} from "../../services/adventure";
import { ChatMessage, getChatHistory, historyToMessages } from "../../services/chat";
import { getErrorMessage, showErrorToast } from "../../utils/feedback";
import {
  fallbackDisplayText,
  fallbackWelcomeMessage,
  formatTime,
  mapAdventureMessage,
  mapAdventureStatus,
  mapChatRole,
  mapConditionStage,
  mapEmotion,
  mapInteractionMessage,
  mapMoodStage,
  mapPetType,
  mapRelationshipStage,
  mapResultType,
} from "../../utils/i18n";
import { interactPet, InteractionType, PetInteractionResult } from "../../services/interaction";
import { getPetDetail, getPetState, PetDetailData } from "../../services/pet";
import { navigateTo, ROUTES } from "../../utils/router";
import { getCurrentPetId, setCurrentPetId } from "../../utils/storage";

let adventurePollingTimer: number | null = null;

interface ChatMessagePreview extends ChatMessage {
  roleText: string;
  emotionText: string;
  createdAtText: string;
}

function toChatMessagePreview(messageList: ChatMessage[]): ChatMessagePreview[] {
  return messageList.map((item) => ({
    ...item,
    roleText: mapChatRole(item.role),
    emotionText: item.emotion ? mapEmotion(item.emotion) : "",
    createdAtText: formatTime(item.createdAt),
  }));
}

Page({
  data: {
    petId: 0,
    loading: false,
    errorText: "",
    emptyText: "",

    actionLoading: false,
    petDetail: null as PetDetailData | null,
    petState: null as PetDetailData | null,
    petTypeText: "",
    relationshipStageText: "",
    moodStageText: "",
    conditionStageText: "",
    welcomeText: "",
    displayTextCn: "",
    interactionResult: null as PetInteractionResult | null,
    interactionTypeText: "",
    interactionEmotionText: "",
    interactionMessageText: "",

    chatPreviewList: [] as ChatMessagePreview[],
    chatLoading: false,
    chatErrorText: "",
    chatEmptyText: "",

    adventureStatus: "empty" as "empty" | "loading" | AdventureStatus,
    adventureStatusText: "未开始",
    adventureId: 0,
    adventureLoading: false,
    adventureResult: null as AdventureResultData | null,
    adventureResultTypeText: "-",
    adventureErrorText: "",
    adventureRewardText: "-",
    adventureStateUpdateText: "-",
  },

  onLoad(query: Record<string, string>) {
    const fromQuery = Number(query.petId || 0);
    const cached = getCurrentPetId();
    const petId = fromQuery || cached || 0;
    if (petId) {
      this.setData({ petId });
      setCurrentPetId(petId);
    }
  },

  onShow() {
    this.refreshPetData();
  },

  onUnload() {
    this.stopAdventurePolling();
  },

  stopAdventurePolling() {
    if (adventurePollingTimer) {
      clearInterval(adventurePollingTimer);
      adventurePollingTimer = null;
    }
  },

  applyPetStateView(detail: PetDetailData, state: PetDetailData) {
    this.setData({
      petTypeText: mapPetType(detail.petType),
      relationshipStageText: mapRelationshipStage(state.relationshipStage),
      moodStageText: mapMoodStage(state.moodStage),
      conditionStageText: mapConditionStage(state.conditionStage),
      welcomeText: fallbackWelcomeMessage(state.welcomeMessage, detail.petName, state.relationshipStage),
      displayTextCn: fallbackDisplayText(
        state.displayText,
        detail.petType,
        state.moodStage,
        state.conditionStage
      ),
    });
  },

  applyInteractionView(result: PetInteractionResult) {
    const interactionTypeTextMap: Record<InteractionType, string> = {
      pet: "抚摸",
      feed: "喂食",
      drink: "喝水",
    };
    this.setData({
      interactionTypeText: interactionTypeTextMap[result.interactionType] || result.interactionType,
      interactionEmotionText: mapEmotion(result.reaction.emotion),
      interactionMessageText: mapInteractionMessage(result.reaction.message),
    });
  },

  async loadChatPreview(petId: number) {
    this.setData({
      chatLoading: true,
      chatErrorText: "",
      chatEmptyText: "",
    });

    try {
      const data = await getChatHistory(petId, 1, 3);
      const messageList = toChatMessagePreview(historyToMessages(data.history || []));
      this.setData({
        chatPreviewList: messageList,
        chatEmptyText: messageList.length === 0 ? "还没有聊天记录，去和它打个招呼吧。" : "",
      });
    } catch (err) {
      const message = getErrorMessage(err, "加载聊天记录失败，请稍后重试");
      this.setData({
        chatErrorText: message,
        chatPreviewList: [],
      });
    } finally {
      this.setData({ chatLoading: false });
    }
  },

  async refreshPetData() {
    this.setData({
      loading: true,
      errorText: "",
      emptyText: "",
    });

    try {
      const detail = await getPetDetail(this.data.petId || undefined);
      const state = await getPetState(detail.petId);
      this.setData({
        petId: detail.petId,
        petDetail: detail,
        petState: state,
      });
      this.applyPetStateView(detail, state);
      setCurrentPetId(detail.petId);
      await this.loadChatPreview(detail.petId);
    } catch (err) {
      const message = getErrorMessage(err, "加载宠物信息失败，请稍后重试");
      if (message.toLowerCase().includes("no pet") || message.toLowerCase().includes("not found")) {
        this.setData({
          emptyText: "还没有宠物，先去上传素材创建一只吧。",
          chatPreviewList: [],
          chatEmptyText: "",
          chatErrorText: "",
        });
      } else {
        this.setData({ errorText: message });
      }
    } finally {
      this.setData({ loading: false });
    }
  },

  async doInteraction(type: InteractionType) {
    if (this.data.actionLoading) {
      return;
    }
    if (!this.data.petId) {
      showErrorToast("缺少宠物信息，请先创建宠物。");
      return;
    }

    this.setData({ actionLoading: true, errorText: "" });
    try {
      const result = await interactPet(type, this.data.petId);
      this.setData({ interactionResult: result });
      this.applyInteractionView(result);
      await this.refreshPetData();
    } catch (err) {
      const message = getErrorMessage(err, "互动失败，请稍后重试");
      this.setData({ errorText: message });
      showErrorToast(message);
    } finally {
      this.setData({ actionLoading: false });
    }
  },

  onPetTap() {
    this.doInteraction("pet");
  },

  onFeedTap() {
    this.doInteraction("feed");
  },

  onDrinkTap() {
    this.doInteraction("drink");
  },

  goChat() {
    if (!this.data.petId) {
      showErrorToast("缺少宠物信息，请先创建宠物。");
      return;
    }
    navigateTo(`${ROUTES.chat}?petId=${this.data.petId}`);
  },

  async onAdventureStartTap() {
    if (
      this.data.adventureLoading ||
      this.data.adventureStatus === "running" ||
      this.data.adventureStatus === "loading"
    ) {
      return;
    }
    if (!this.data.petId) {
      showErrorToast("缺少宠物信息，请先创建宠物。");
      return;
    }

    this.setData({
      adventureLoading: true,
      adventureErrorText: "",
      adventureStatus: "loading",
      adventureStatusText: mapAdventureStatus("loading"),
      adventureResult: null,
      adventureResultTypeText: "-",
      adventureRewardText: "-",
      adventureStateUpdateText: "-",
    });

    try {
      const data = await startAdventure(this.data.petId, 8);
      this.setData({
        adventureId: data.adventureId || this.data.adventureId,
        adventureStatus: data.status || "running",
        adventureStatusText: mapAdventureStatus(data.status || "running"),
        adventureResult: data,
      });
      if ((data.status || "running") === "running") {
        this.startAdventurePolling();
      }
    } catch (err) {
      const message = getErrorMessage(err, "发起冒险失败，请稍后重试");
      this.setData({
        adventureStatus: "empty",
        adventureStatusText: mapAdventureStatus("empty"),
        adventureErrorText: message,
      });
      showErrorToast(message);
    } finally {
      this.setData({ adventureLoading: false });
    }
  },

  startAdventurePolling() {
    this.stopAdventurePolling();
    adventurePollingTimer = setInterval(async () => {
      if (!this.data.adventureId) {
        return;
      }
      try {
        const result = await getAdventureResult(this.data.adventureId);
        await this.applyAdventureResult(result);
      } catch (_err) {
        // keep running state; user can query manually
      }
    }, 3000) as unknown as number;
  },

  async onAdventureQueryTap() {
    if (this.data.adventureLoading || !this.data.adventureId) {
      return;
    }
    this.setData({ adventureLoading: true, adventureErrorText: "" });
    try {
      const result = await getAdventureResult(this.data.adventureId);
      await this.applyAdventureResult(result);
    } catch (err) {
      const message = getErrorMessage(err, "查询冒险结果失败，请稍后重试");
      this.setData({ adventureErrorText: message });
      showErrorToast(message);
    } finally {
      this.setData({ adventureLoading: false });
    }
  },

  async applyAdventureResult(result: AdventureResultData) {
    const status = result.status || "running";
    const resultMessage = mapAdventureMessage(result.resultMessage || result.message || "");
    this.setData({
      adventureStatus: status,
      adventureStatusText: mapAdventureStatus(status),
      adventureResult: {
        ...result,
        resultMessage,
      },
      adventureId: result.adventureId || this.data.adventureId,
      adventureResultTypeText: mapResultType(result.resultType),
      adventureRewardText: result.rewardPayload ? JSON.stringify(result.rewardPayload) : "-",
      adventureStateUpdateText: result.stateUpdate ? JSON.stringify(result.stateUpdate) : "-",
    });

    if (status !== "running") {
      this.stopAdventurePolling();
      await this.refreshPetData();
    }
  },
});
