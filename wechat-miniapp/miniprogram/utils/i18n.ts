const RELATIONSHIP_STAGE_CN: Record<string, string> = {
  new: "初识",
  familiar: "熟悉",
  close: "亲密",
  bonded: "羁绊",
};

const MOOD_STAGE_CN: Record<string, string> = {
  low: "低落",
  normal: "平稳",
  happy: "开心",
};

const CONDITION_STAGE_CN: Record<string, string> = {
  weak: "较弱",
  stable: "稳定",
  energetic: "充沛",
};

const EMOTION_CN: Record<string, string> = {
  happy: "开心",
  excited: "兴奋",
  relaxed: "放松",
  satisfied: "满足",
  content: "惬意",
  calm: "平静",
  relieved: "安心",
  comfort: "舒服",
  gentle: "温柔",
  caring: "关心",
  soft: "柔和",
  warm: "温暖",
  sweet: "亲昵",
  playful: "活泼",
  bright: "明朗",
};

const RESULT_TYPE_CN: Record<string, string> = {
  happy: "开心时刻",
  gift: "带回礼物",
  dialogue: "遇见故事",
  normal: "普通散步",
};

const PET_TYPE_CN: Record<string, string> = {
  cat: "猫咪",
  dog: "狗狗",
  unknown: "小可爱",
};

const CHAT_ROLE_CN: Record<string, string> = {
  user: "我",
  pet: "宠物",
};

const ADVENTURE_STATUS_CN: Record<string, string> = {
  empty: "未开始",
  loading: "发起中",
  running: "进行中",
  success: "已完成",
  failed: "已失败",
};

const GENERATE_STATUS_CN: Record<string, string> = {
  idle: "未开始",
  pending: "排队中",
  processing: "生成中",
  success: "已完成",
  failed: "失败",
};

function hasChinese(text: string): boolean {
  return /[\u4e00-\u9fa5]/.test(text);
}

export function mapRelationshipStage(stage: string): string {
  return RELATIONSHIP_STAGE_CN[stage] || "未知";
}

export function mapMoodStage(stage: string): string {
  return MOOD_STAGE_CN[stage] || "未知";
}

export function mapConditionStage(stage: string): string {
  return CONDITION_STAGE_CN[stage] || "未知";
}

export function mapEmotion(emotion: string): string {
  return EMOTION_CN[emotion] || "平静";
}

export function mapResultType(resultType?: string): string {
  if (!resultType) {
    return "待结算";
  }
  return RESULT_TYPE_CN[resultType] || "普通结果";
}

export function mapPetType(petType?: string): string {
  if (!petType) {
    return "小可爱";
  }
  return PET_TYPE_CN[petType] || petType;
}

export function mapChatRole(role: "user" | "pet"): string {
  return CHAT_ROLE_CN[role] || role;
}

export function mapAdventureStatus(status: string): string {
  return ADVENTURE_STATUS_CN[status] || "未知状态";
}

export function mapGenerateStatus(status: string): string {
  return GENERATE_STATUS_CN[status] || "未知状态";
}

export function fallbackWelcomeMessage(
  welcomeMessage: string | undefined,
  petName: string,
  relationshipStage: string
): string {
  if (welcomeMessage && hasChinese(welcomeMessage)) {
    return welcomeMessage;
  }
  const stage = mapRelationshipStage(relationshipStage);
  return `${petName}正在等你回来，当前关系：${stage}。`;
}

export function fallbackDisplayText(
  displayText: string | undefined,
  petType: string,
  moodStage: string,
  conditionStage: string
): string {
  if (displayText && hasChinese(displayText)) {
    return displayText;
  }
  return `${mapPetType(petType)}今天心情${mapMoodStage(moodStage)}，状态${mapConditionStage(
    conditionStage
  )}。`;
}

export function formatTime(isoText: string): string {
  const date = new Date(isoText);
  if (Number.isNaN(date.getTime())) {
    return isoText;
  }
  const month = date.getMonth() + 1;
  const day = date.getDate();
  const hour = `${date.getHours()}`.padStart(2, "0");
  const minute = `${date.getMinutes()}`.padStart(2, "0");
  return `${month}/${day} ${hour}:${minute}`;
}

export function mapValidationTip(tip: string): string {
  const tipMap: Record<string, string> = {
    "No clear pet subject detected. Please try another file.": "未识别到清晰宠物主体，请换一张更清晰的素材。",
    "Pet type is unclear. Try a closer cat/dog shot.": "宠物类型不够清晰，请拍近一点再试。",
    "Pet type auto-assigned by mock fallback rule.": "当前为演示模式，已自动识别宠物类型。",
    "Media quality is low. Please upload a clearer file.": "素材质量较低，请上传更清晰的图片或视频。",
    "Media is valid for generation.": "素材校验通过，可进入下一步生成。",
  };
  return tipMap[tip] || tip;
}

export function mapInteractionMessage(message: string): string {
  const msgMap: Record<string, string> = {
    "Petting feels nice.": "它被摸得很舒服。",
    "More petting, please.": "它还想再被摸摸。",
    "That was very soothing.": "这一下让它很放松。",
    "Yummy, I am full now.": "吃得很香，它现在很满足。",
    "This meal is great.": "这顿饭它很喜欢。",
    "Thanks for the food.": "它开心地谢谢你喂食。",
    "Refreshing water.": "这口水很解渴。",
    "I needed that.": "它刚好很需要补水。",
    "I feel better now.": "它喝完水感觉更好了。",
  };
  return msgMap[message] || message;
}

export function mapAdventureMessage(message?: string): string {
  if (!message) {
    return "等待冒险结果...";
  }
  const msgMap: Record<string, string> = {
    "Adventure is still running.": "冒险还在进行中，稍后再来看看。",
    "Your pet came back smiling with bright eyes.": "它满脸笑意地回来了，看起来特别开心。",
    "Your pet brought back a tiny gift for you.": "它给你带回了一份小礼物。",
    "Your pet met a new friend and learned a cute story.": "它遇见了新朋友，还听到了有趣的小故事。",
    "A calm walk outside, safe and steady.": "它在外面散了会步，平安又放松。",
  };
  return msgMap[message] || message;
}
