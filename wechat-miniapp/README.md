# Pet AI WeChat Mini Program (MVP)

Native WeChat Mini Program frontend built with TypeScript.

Current requirements source of truth:

- `../docs/CURRENT_REQUIREMENTS_ARCHIVE.md`

## 1. Project Structure

```text
wechat-miniapp/
|- project.config.json
|- package.json
|- tsconfig.json
|- SUBMISSION_CHECKLIST.md
|- QA_SMOKE_TEST.md
|- miniprogram/
|  |- app.ts
|  |- app.json
|  |- pages/
|  |  |- splash/
|  |  |- privacy/
|  |  |- terms/
|  |  |- upload/
|  |  |- generating/
|  |  |- naming/
|  |  |- pet-home/
|  |- packageA/
|  |  |- chat/
|  |- services/
|  |- utils/
|  |- components/
|  |- styles/
|- typings/
```
## 2. Quick Start

1. Install dependencies:

```bash
npm install
```

2. Run TypeScript check:

```bash
npm run type-check
```

3. Open WeChat DevTools and import local project:
   - Project path: `D:\pet_project\wechat-miniapp`
   - Mini program root: `miniprogram/`
   - Replace `project.config.json` `appid` placeholder (`touristappid`) with your real AppID before submission.

## 3. Runtime Config (BASE_URL)

Configured in `miniprogram/services/config.ts`:

- Default: `http://127.0.0.1:8000` (local simulator)
- Supports runtime override via local storage key `pet_ai_api_base_url`
- Helper methods:
  - `getBaseUrl()`
  - `setBaseUrl(url)`
  - `getDefaultBaseUrl()`

Real-device debugging cannot use `127.0.0.1`. Use LAN IP or a test backend domain, such as:

- `http://192.168.x.x:8000`
- `https://your-test-api.example.com`

## 4. Guest Mode

No login page in MVP.

- App launch automatically calls `POST /api/v1/session/init`
- `guestId` is cached locally
- Requests automatically inject `X-Guest-Id`
- If token exists in storage, `Authorization: Bearer <token>` is also injected

Backend response contract:

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

## 5. Main Integration Flow

1. `pages/splash`: initialize session and route by pet existence
2. `pages/upload`: media select -> upload -> validate
3. `pages/generating`: create generation task + polling result
4. `pages/naming`: create pet and cache `petId`
5. `pages/pet-home`: detail/state + interaction + adventure + chat entry
6. `packageA/chat`: history query + send message

## 6. Backend API Dependencies

- `POST /api/v1/session/init`
- `POST /api/v1/pet/upload`
- `POST /api/v1/pet/validate`
- `POST /api/v1/pet/generate`
- `GET /api/v1/pet/generate/result`
- `POST /api/v1/pet/create`
- `GET /api/v1/pet/detail`
- `GET /api/v1/pet/state`
- `POST /api/v1/pet/interact/pet`
- `POST /api/v1/pet/interact/feed`
- `POST /api/v1/pet/interact/drink`
- `POST /api/v1/pet/chat`
- `GET /api/v1/pet/chat/history`
- `POST /api/v1/pet/interact/adventure/start`
- `GET /api/v1/pet/interact/adventure/result`

## 7. Privacy and Policy Pages

Submission placeholders included:

- `pages/privacy/index`
- `pages/terms/index`

These pages must be replaced by legal-approved content before production release.

## 8. Submission Preparation Checklist (Summary)

Before submission, ensure:

1. Replace placeholder AppID in `project.config.json`
2. Complete mini program privacy protection guide in WeChat admin
3. Prepare stable test environment for review
4. Configure legal request/upload domains
5. Fill product metadata: name, icon, introduction, screenshots, category, feature page descriptions
6. Run smoke tests in `QA_SMOKE_TEST.md`
7. Verify detailed checklist in `SUBMISSION_CHECKLIST.md`

## 9. Requirement Governance

Historical MVP requirements have been consolidated into:

- `../docs/CURRENT_REQUIREMENTS_ARCHIVE.md`

If this README conflicts with that archive, use the archive as the current product baseline.

