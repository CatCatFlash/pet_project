interface IAppGlobalData {
  guestId: string;
  token: string;
  bootError: string;
  bootPromise?: Promise<string>;
}

interface IAppOption {
  globalData: IAppGlobalData;
}
