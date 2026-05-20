export const ROUTES = {
  splash: "/pages/splash/index",
  upload: "/pages/upload/index",
  generating: "/pages/generating/index",
  naming: "/pages/naming/index",
  petHome: "/pages/pet-home/index",
  chat: "/packageA/chat/index",
};

export function redirectTo(url: string): void {
  wx.redirectTo({ url });
}

export function reLaunch(url: string): void {
  wx.reLaunch({ url });
}

export function navigateTo(url: string): void {
  wx.navigateTo({ url });
}
