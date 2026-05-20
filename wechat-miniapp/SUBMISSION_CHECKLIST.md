# Mini Program Submission Checklist

## A. Code Readiness

- [ ] `npm run type-check` passes with zero errors
- [ ] No debug text / placeholder logs exposed to users
- [ ] Loading / empty / error states are visible on core pages
- [ ] Buttons are protected against repeated submit (`sending`, `actionLoading`, `adventureLoading`, generation polling)
- [ ] No broken navigation for missing `petId` scenarios
- [ ] Core page routes are reachable from app flow

## B. Configuration Readiness

- [ ] Replace `project.config.json` `appid` placeholder with real AppID
- [ ] Confirm `miniprogramRoot` and `srcMiniprogramRoot` are both `miniprogram/`
- [ ] Configure legal domains in WeChat admin:
  - [ ] Request domain
  - [ ] Upload domain
  - [ ] Any websocket/download domain if used
- [ ] Set backend `BASE_URL` for review environment (LAN IP is for local only)
- [ ] Confirm backend environment is online and stable during review window

## C. Privacy and Compliance

- [ ] Privacy Notice page content finalized and approved (`pages/privacy/index`)
- [ ] Service Terms content finalized and approved (`pages/terms/index`)
- [ ] WeChat user privacy protection guide is completed in admin
- [ ] Data handling scope documented for current MVP:
  - [ ] Selected image/video files for upload
  - [ ] Generated interaction/chat/adventure content
  - [ ] Basic client/device/network runtime metadata (WeChat runtime context)
- [ ] Sensitive data collection claims match actual implementation

## D. Suggested Review Description

Use this as baseline in submission form:

1. Product summary:
   - Guest-mode pet companion mini program MVP.
   - Users can upload media, generate a pet, and interact via actions/chat/adventure.
2. Core pages:
   - Splash, Upload, Generating, Naming, Pet Home, Chat.
3. Privacy statement:
   - Selected media is uploaded for pet validation and generation.
   - No forced account login in current MVP.

## E. Post-Submission Regression

- [ ] Re-run full smoke path after any hotfix
- [ ] Validate `session/init` and guest header injection
- [ ] Validate upload + validate + generate + create + detail/state
- [ ] Validate interaction/chat/adventure still write and read data normally
- [ ] Confirm no domain/config rollback happened during release edits
