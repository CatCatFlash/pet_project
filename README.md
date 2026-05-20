# Pet AI Companion Backend (MVP)

FastAPI backend for front-end integration of the Pet AI Companion MVP.

Current requirements source of truth:

- `docs/CURRENT_REQUIREMENTS_ARCHIVE.md`

## 1. Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy 2.x
- Alembic
- MySQL 8
- Redis

## 2. Local Startup

### 2.1 Prepare env

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 2.2 Start MySQL and create DB

```sql
CREATE DATABASE IF NOT EXISTS pet_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2.3 Start Redis

If Redis is installed as Windows service:

```powershell
Get-Service *redis*
Start-Service Redis
```

If using local redis-server executable:

```powershell
redis-server
```

### 2.4 Run Alembic migration

```bash
alembic upgrade head
alembic current
```

### 2.5 Start API service

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

## 3. API Docs

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## 4. Guest Mode Usage

Identity rules:

- Guest mode: `X-Guest-Id: <guest_id>`
- Logged in user: `Authorization: Bearer <token>`

Initialize guest session:

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/session/init" \
  -H "Content-Type: application/json" \
  -d "{\"guestId\":\"guest_device_001\"}"
```

## 5. Core Integration APIs

### 5.1 Auth and session

- `POST /api/v1/auth/send-code`
- `POST /api/v1/auth/login`
- `POST /api/v1/session/init`
- `GET /api/v1/user/profile`

### 5.2 Pet media and generation

- `POST /api/v1/pet/upload`
- `POST /api/v1/pet/validate`
- `POST /api/v1/pet/generate`
- `GET /api/v1/pet/generate/result`
- `POST /api/v1/pet/create`

### 5.3 Pet home

- `GET /api/v1/pet/detail`
- `GET /api/v1/pet/state`

### 5.4 Basic interaction

- `POST /api/v1/pet/interact/pet`
- `POST /api/v1/pet/interact/feed`
- `POST /api/v1/pet/interact/drink`

### 5.5 Chat

- `POST /api/v1/pet/chat`
- `GET /api/v1/pet/chat/history`

### 5.6 Adventure

- `POST /api/v1/pet/interact/adventure/start`
- `GET /api/v1/pet/interact/adventure/result`

## 6. Current Return Format

Success:

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

Failure (HTTPException / validation / unexpected exception are wrapped):

```json
{
  "code": 400,
  "message": "error detail",
  "data": {}
}
```

## 7. Layering Notes

- Router: request/response wiring only.
- Service: core domain logic (auth/media/generation/state/interaction/chat/adventure).
- Repository layer: not extracted yet in MVP (DB operations are in services).

## 8. Completed vs Pending

Completed:

1. Project skeleton
2. Database models + migration
3. Login with mock SMS code
4. Guest mode identity
5. Media upload and validation
6. Pet generation and pet creation flow
7. Pet detail/state homepage API
8. Basic interaction (pet/feed/drink)
9. Text chat (DeepSeek-compatible real provider first, mock fallback)
10. Adventure start/result (lazy settlement)

Pending (not in MVP now):

1. Real SMS provider
2. Real AI image generation
3. Production prompt and safety tuning for real LLM integration
4. Voice interaction
5. Adventure async worker/Celery pipeline
6. Complex map/inventory gameplay

## 9. Requirement Governance

Historical MVP requirements have been consolidated into:

- `docs/CURRENT_REQUIREMENTS_ARCHIVE.md`

If this README conflicts with that archive, use the archive as the current product baseline.
