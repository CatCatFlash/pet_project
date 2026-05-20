# QA Smoke Test (MVP)

## 0. Preconditions

- Backend service is running and reachable from mini program `BASE_URL`
- Database and Redis are available
- Mini program has valid request/upload domain config (or local devtools exemption)

## 1. Launch and Session Init

1. Open mini program to `splash`
2. Verify `POST /api/v1/session/init` is called
3. Verify `guestId` is cached and subsequent requests include `X-Guest-Id`

Expected:
- No blocking error on splash
- Auto route to upload page (no pet) or pet-home (existing pet)

## 2. Upload -> Validate -> Generate -> Create Pet

1. Upload page: select one image/video
2. Trigger upload API: `POST /api/v1/pet/upload`
3. Trigger validate API: `POST /api/v1/pet/validate`
4. If valid, enter generating page
5. Trigger generate API: `POST /api/v1/pet/generate`
6. Poll result API: `GET /api/v1/pet/generate/result` until success
7. Naming page: submit name with `POST /api/v1/pet/create`

Expected:
- Create success and redirect to pet-home
- `petId` cached in local storage

## 3. Pet Home Basic Checks

1. Open pet-home
2. Verify detail API: `GET /api/v1/pet/detail`
3. Verify state API: `GET /api/v1/pet/state`
4. Check stage fields and texts are rendered

Expected:
- Pet image/name/type visible
- relationship/mood/condition stages visible

## 4. Interaction Smoke

1. Tap `Pet`
2. Tap `Feed`
3. Tap `Drink`

Expected:
- Each call returns feedback and state update
- Buttons are disabled during request
- Detail/state are refreshed after success

## 5. Chat Smoke

1. Enter chat page from pet-home
2. Load history via `GET /api/v1/pet/chat/history`
3. Send message via `POST /api/v1/pet/chat`

Expected:
- User message + pet reply appended to message list
- Sending button disabled while request is in flight

## 6. Adventure Smoke

1. Tap `Start Adventure` on pet-home
2. Verify start API: `POST /api/v1/pet/interact/adventure/start`
3. While running, tap `Query Result`
4. Verify result API: `GET /api/v1/pet/interact/adventure/result`

Expected:
- Running status visible during adventure
- Final result shows `resultType/resultMessage/rewardPayload`
- Detail/state refresh after adventure completes

## 7. Failure Path Spot Check

1. Disconnect backend and trigger one request
2. Restore backend and retry

Expected:
- User-facing error/toast appears
- Retry path works and flow recovers
