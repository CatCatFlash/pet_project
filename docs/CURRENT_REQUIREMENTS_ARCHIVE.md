# Current Requirements Archive

Last updated: 2026-05-10

## 1. Purpose

This document consolidates historical MVP requirements into the current product baseline.

Use this file as the single source of truth for:

- current MVP scope
- included and excluded capabilities
- acceptance baseline
- priority order
- exception and failure-path handling

If other documents conflict with this file, this file wins for current product judgment.

## 2. Product Positioning

Product name:

- Pet AI Companion MVP

Current form:

- WeChat Mini Program frontend
- FastAPI backend
- guest-first experience without mandatory login

Core value in current MVP:

- user uploads one pet-related media asset
- system validates and generates a virtual pet
- user completes naming
- user enters pet home and performs lightweight interactions
- user can continue companionship through chat and adventure

## 3. Current MVP Scope

### 3.1 Included

P0 core closed loop:

1. Session initialization in guest mode
2. Media upload
3. Media validation
4. Pet generation task creation
5. Generation result polling
6. Pet creation and naming
7. Pet home detail and state display
8. Basic interactions: pet, feed, drink
9. Text chat with pet
10. Adventure start and result query

P1 supporting capabilities already reflected in current implementation/docs:

1. Logged-in token can coexist with guest identity
2. Local storage of `guestId` and `petId`
3. Standard backend response envelope
4. Smoke-testable core user flow
5. Privacy page and terms page placeholders for submission

### 3.2 Explicitly Excluded

The following are not part of current MVP commitment:

1. Mandatory account login before usage
2. Real SMS provider integration
3. Real AI image generation pipeline
4. Voice interaction
5. Complex map or inventory gameplay
6. Fully asynchronous adventure worker pipeline
7. Production-grade prompt/safety tuning commitments beyond current basic availability
8. Legal-finalized privacy/terms content

## 4. User Flow Baseline

Primary flow:

1. User opens mini program
2. App initializes session with `POST /api/v1/session/init`
3. If no pet exists, route to upload flow
4. User uploads one image or video
5. System validates media
6. If validation passes, system starts pet generation
7. Frontend polls until generation result is available
8. User submits pet name and creates pet
9. User enters pet home
10. User performs interaction, chat, or adventure

Secondary return flow:

1. Existing guest user reopens app
2. Session is restored with cached `guestId`
3. If pet already exists, app routes directly to pet home

## 5. Functional Requirements

### 5.1 Identity and Session

- MVP supports guest-first usage.
- App launch should initialize a guest session automatically.
- `guestId` should be cached locally and reused.
- If token exists, requests may carry both guest context and bearer token.
- No dedicated login page is required in current MVP.

### 5.2 Media Upload and Validation

- User can choose one pet-related image or video from the client.
- Frontend uploads media through backend API.
- Backend validates whether uploaded media is acceptable for pet generation.
- Invalid media must stop the generation flow and return user-visible feedback.

### 5.3 Pet Generation and Creation

- Valid media can start a generation task.
- Generation result is retrieved by polling.
- User must provide a pet name before final pet creation.
- Successful creation should persist `petId` locally and route user to pet home.

### 5.4 Pet Home

- Pet home must display pet detail and current state.
- At minimum, current docs expect image, name, type, and stage-like state fields.
- Pet home is the central hub for interaction, chat entry, and adventure entry.

### 5.5 Basic Interaction

- User can trigger `pet`, `feed`, and `drink`.
- Requests should be protected against repeated submission while in flight.
- Success should refresh visible pet detail/state.

### 5.6 Chat

- User can enter chat page from pet home.
- Chat history can be queried.
- User can send text message and receive pet reply.
- Sending state must prevent duplicate submission during request.

### 5.7 Adventure

- User can start one adventure from pet home.
- User can query adventure result while it is running or after completion.
- Final result should expose outcome-oriented fields such as result type, result message, and reward payload.
- Pet detail/state should refresh after adventure settlement.

## 6. Acceptance Baseline

Current acceptance baseline is inherited from the existing smoke test and submission materials.

Release is considered minimally acceptable when:

1. Splash can initialize session without blocking the user
2. User can complete upload -> validate -> generate -> create pet
3. Pet home can render detail and state
4. Pet/feed/drink actions succeed and refresh state
5. Chat history can load and new message exchange succeeds
6. Adventure can start, show running state, and return final result
7. Failure toast or error feedback is visible when backend is unavailable
8. Retry path works after service recovery

## 7. Priority Order

### P0 Must Hold

1. End-to-end pet creation closed loop
2. Pet home availability after creation
3. Interaction/chat/adventure core usability
4. Guest session continuity
5. Basic failure feedback and retry viability

### P1 Should Hold

1. Mini program submission readiness
2. Placeholder compliance pages and checklist completion
3. Stable request guarding for repeated taps
4. Consistent API envelope and client integration contract

### P2 Later

1. Real login growth path
2. Real provider integrations
3. Richer gameplay systems
4. Advanced AI quality and operations layer

## 8. Exception and Failure Paths

### 8.1 Session Init Failure

- User should not stay on a silent blank screen.
- App should show visible error feedback.
- User should have a retry path.

### 8.2 Upload Failure

- Upload failure must block subsequent validate/generate steps.
- User should be told upload failed and can retry selection/upload.

### 8.3 Validation Failure

- Invalid media must not enter generation.
- User remains in upload flow and receives clear feedback.

### 8.4 Generation Delay or Failure

- Generating page may remain in polling state while task is unfinished.
- If generation fails or times out, user needs visible feedback and a recoverable path.
- Recovery path may be retrying generation or returning to upload, depending on current implementation.

### 8.5 Missing `petId`

- Broken navigation from missing local pet context is not acceptable.
- App should prevent dead-end entry into pet-home or dependent pages.

### 8.6 Repeated Taps

- Interaction, chat send, and adventure actions must guard against duplicate submission while request is pending.

### 8.7 Backend Unavailable

- User-facing error/toast must appear.
- After backend recovery, user should be able to retry and continue the flow.

## 9. Document Relationship

The following documents remain useful but are subordinate execution artifacts:

- root `README.md`: backend setup and API integration summary
- `wechat-miniapp/README.md`: mini program setup and integration summary
- `wechat-miniapp/QA_SMOKE_TEST.md`: smoke execution checklist
- `wechat-miniapp/SUBMISSION_CHECKLIST.md`: submission readiness checklist

This document is the consolidated current requirements archive.
