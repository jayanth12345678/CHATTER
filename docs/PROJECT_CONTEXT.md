# Chatter — project context (read this first)

_Last updated: 2026-12-06. This file is the shared brain of the project. Any new chat session or agent should read it before changing code._

## What we are building

An **anonymous 1:1 chat website**, inspired by <https://animochat.com/>:

- 18+ consent gate before anything else (already built in REST).
- No sign-up, no real name, throwaway display names.
- Tap a button → join a queue → get matched with a random person → chat in real time.
- Later: typing indicators, presence, reconnect, skip, mini-games, photo sharing with moderation, "Freedom Wall", reports/block.
- UI styling inspiration: <https://jellykit.site/> — clean typography, token-driven CSS, minimal/privacy-first feel. We will turn that into `tokens.css` in the UI block, not now.

## Repository

- Remote: <https://github.com/jayanth12345678/CHATTER.git> (branch `main`).
- Git root: `D:\JAYANTHCHAT\chatter` (not `backend/`). First commit: `d8cfd43`.
- `.gitignore` excludes `venv/`, caches, `.env*` and `node_modules/`.

## Folder map

| Path | Role |
|---|---|
| `chatter/backend/` | **The code we actually edit.** FastAPI REST slice (sessions + health). |
| `chatter/architecture/` | 7 Mermaid PNGs = the target architecture. Read them as the map. |
| `chatter/docker-compose.yml` | Infrastructure. Today: Postgres only. Redis is the next addition. |
| `chatter/docs/` | This context file, `ROADMAP.md`, `PROTOCOL.md`. |
| `D:\JAYANTHCHAT\reference\` | A **read-only planning reference** from a previous session. It contains a fuller docs set, a `router → service → repository` backend, a WS envelope, Alembic, and a React+TS frontend. Use it as a pattern library — do not edit it. |

## Target architecture (from the diagrams)

```
Browser (React + TS)
   ├── HTTPS / REST  ──┐
   └── WSS / WebSocket ─┤
                        ▼
              Nginx / Caddy (reverse proxy, TLS, WS upgrade)
                ┌───────┴────────┐
                ▼                ▼
        FastAPI API        FastAPI Realtime
        (REST)             (WebSocket gateway)
        users, sessions,   presence, matching, room state,
        reports, URLs      chat, typing, games
                │                │
        PostgreSQL        Redis (cache + real-time state:
        (durable truth)    queue ZSET, presence TTL, pub/sub,
                           rate limits, game state)
                │
        RabbitMQ → Workers → S3/R2 (moderation, cleanup, reports)
```

Key rule from the diagrams/ADRs: **the two FastAPI services share nothing in memory**. Anything that must be seen by both lives in Postgres (durable) or Redis (transient).

## Current state of `chatter/backend` (verified 2026-12-06)

| Area | What exists |
|---|---|
| Entry point | `main.py` builds `FastAPI()`, installs error handlers, includes `health` + `sessions` routers. |
| Errors | `api/errors.py` — one JSON shape: `{error:{code,message,...}}`; codes `HTTP_ERROR`, `VALIDATION_ERROR`, `DATABASE_UNAVAILABLE`, `INTERNAL`. |
| Health | `GET /` → hello; `GET /db-check` → `SELECT 1` in Postgres; `GET /redis-check` → `PING`. Both helpers fail loudly on connection errors. |
| DB | `db/connection.py` — async SQLAlchemy engine, `postgresql+asyncpg://chatter:chatter@localhost:5433/chatter`. `db/redis.py` — async `redis.asyncio` pool at `redis://localhost:6379/0` (`decode_responses=True`), with `check_redis()`, `close_redis()`, and tiny `set_value`/`get_value` learning helpers. |
| Tables | `models/entities.py` — `consents` (legal proof) and `sessions` (anonymous identity, token hash, status, last_seen_at, end_reason). |
| Schemas | `schemas/session.py` — `SessionRequest` (`extra=forbid`, `age_confirmed: Literal[True]`), `SessionResponse`; terms/privacy version `2026-01-01`. |
| Service | `services/session_service.py` — random token, SHA-256 hash (raw token never stored), random display name, consent+session in one transaction, resume by token hash, refreshes `last_seen_at`. |
| Routes | `POST /v1/sessions` (201, sets `HttpOnly` cookie `chatter_session`, `SameSite=Lax`, `Secure` in prod, `no-store`); `GET /v1/sessions/me` (401 without cookie). |
| Tables creation | `scripts/create_tables.py` — `Base.metadata.create_all` (safe to rerun). |
| Tests | `tests/test_sessions.py` (7 end-to-end) + `tests/test_redis.py` (1 contract test with a fake). **8 passing.** `scripts/redis_smoke.py` is the manual live-Redis script (`python -m scripts.redis_smoke`). `pytest.ini` sets asyncio auto mode. |
| Infra | Docker Postgres 16 on host port **5433** (`chatter-postgres-1`) and Redis 7 on host port **6379** (`chatter-redis-1`), both healthy. Redis persistence off — queue/presence are allowed to vanish on restart. |
| Environment | Python 3.13.9. venv at `chatter/venv`. Installed: fastapi, uvicorn, sqlalchemy, asyncpg, pydantic, httpx, pytest, pytest-asyncio, websockets, `redis 6.4.0` (async client). |
| Not present | No frontend in `chatter/` (there is one in `reference/frontend`). No WebSocket code yet. No RabbitMQ. No Nginx/Caddy. |

## Decisions already made

1. **Cookie-only identity** — token lives in an `HttpOnly` cookie; only `sha256(token)` is stored. WS must authenticate with that same cookie, never a token in the URL.
2. **Contract-first WS** — `docs/PROTOCOL.md` is the source of truth; edit the doc before editing code.
3. **Small steps** — one block at a time, each with a runnable check. See `ROADMAP.md`.
4. **No new dependencies without saying so out loud** — we will install the Redis client together, as part of Step 2.

## Commands (from `chatter/`)

```powershell
docker compose up -d                       # start infrastructure
docker compose ps                          # see health
.\venv\Scripts\python.exe -m pytest -q     # run backend tests (from backend/)
.\venv\Scripts\python.exe scripts\create_tables.py
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000   # from backend/
```

## Working agreement

Read `AGENTS.md` (project root) before implementing anything. In short: **one step per session, explain before code, verify with a real command, then stop.**
