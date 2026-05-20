import { ChatMessage, getChatHistory, historyToMessages, sendChat } from "../../services/chat";
import { getErrorMessage, showErrorToast } from "../../utils/feedback";
import { formatTime, mapChatRole, mapEmotion } from "../../utils/i18n";
import { getCurrentPetId, setCurrentPetId } from "../../utils/storage";

interface ChatMessageView extends ChatMessage {
  roleText: string;
  emotionText: string;
  createdAtText: string;
}

function toChatMessageView(messageList: ChatMessage[]): ChatMessageView[] {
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
    messageList: [] as ChatMessageView[],
    inputValue: "",
    loading: false,
    sending: false,
    errorText: "",
    emptyText: "",
  },

  onLoad(query: Record<string, string>) {
    const fromQuery = Number(query.petId || 0);
    const cached = getCurrentPetId();
    const petId = fromQuery || cached || 0;
    if (petId) {
      this.setData({ petId });
      setCurrentPetId(petId);
    }
    this.loadHistory();
  },

  async loadHistory() {
    if (!this.data.petId) {
      this.setData({
        loading: false,
        messageList: [],
        emptyText: "还没有宠物，先去创建一只再来聊天吧。",
      });
      return;
    }

    this.setData({
      loading: true,
      errorText: "",
      emptyText: "",
    });

    try {
      const data = await getChatHistory(this.data.petId || undefined, 1, 30);
      const messageList = toChatMessageView(historyToMessages(data.history || []));
      this.setData({
        messageList,
        emptyText: messageList.length === 0 ? "还没有聊天记录，先和它打个招呼吧。" : "",
      });
    } catch (err) {
      const message = getErrorMessage(err, "加载聊天记录失败，请稍后重试");
      this.setData({
        errorText: message,
      });
      showErrorToast(message);
    } finally {
      this.setData({ loading: false });
    }
  },

  onInputChange(e: WechatMiniprogram.Input) {
    this.setData({ inputValue: e.detail.value || "" });
  },

  async onSendTap() {
    const text = (this.data.inputValue || "").trim();
    if (!text || this.data.sending) {
      return;
    }
    if (!this.data.petId) {
      showErrorToast("缺少宠物信息，请先创建宠物。");
      return;
    }

    this.setData({ sending: true, errorText: "" });

    try {
      const data = await sendChat(text, this.data.petId);
      const now = new Date().toISOString();
      const newMessages: ChatMessage[] = [
        {
          id: `${data.chatId}-u`,
          role: "user",
          content: data.message,
          emotion: "",
          createdAt: now,
        },
        {
          id: `${data.chatId}-p`,
          role: "pet",
          content: data.reply,
          emotion: data.emotion || "",
          createdAt: now,
        },
      ];
      const newMessageView = toChatMessageView(newMessages);
      this.setData({
        messageList: [...this.data.messageList, ...newMessageView],
        inputValue: "",
        emptyText: "",
      });
    } catch (err) {
      const message = getErrorMessage(err, "发送失败，请稍后重试");
      this.setData({ errorText: message });
      showErrorToast(message);
    } finally {
      this.setData({ sending: false });
    }
  },
});
