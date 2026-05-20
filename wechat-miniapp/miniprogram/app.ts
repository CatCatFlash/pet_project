import { ensureGuestSession } from "./services/guest";
import { getToken, setGuestId, setToken } from "./utils/storage";

App({
  globalData: {
    guestId: "",
    token: "",
    bootError: "",
    bootPromise: undefined as Promise<string> | undefined,
  },

  onLaunch() {
    const token = getToken();
    if (token) {
      this.globalData.token = token;
      setToken(token);
    }

    this.globalData.bootPromise = ensureGuestSession()
      .then((guestId) => {
        this.globalData.guestId = guestId;
        setGuestId(guestId);
        return guestId;
      })
      .catch((err: Error) => {
        this.globalData.bootError = err.message || "Guest init failed";
        throw err;
      });
  },
});
