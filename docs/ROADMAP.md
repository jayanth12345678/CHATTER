# Roadmap — micro-steps (learn one at a time)

Legend: ✅ done · 🚧 current · ⬜ next · ⬜ planned

Rule: **never implement a later step early.** Each step ends with a command you can run and see with your own eyes. We update `PROJECT_CONTEXT.md` after each step.

The big target (from `architecture/` diagrams) is Blocks 0–8 in `reference/docs/blocks.md`. We are starting from a smaller REST-only codebase, so we begin with the foundations and rebuild the ladder rung by rung.

---

## Step 0 — Understand the map ✅ (done)

- Read all code in `backend/`, all 7 architecture diagrams, both reference sites.
- Created `docs/PROJECT_CONTEXT.md`, `docs/PROTOCOL.md`, `AGENTS.md`, and a project skill.
- Check: `docker compose ps` shows Postgres healthy; 7 tests pass.

## Step 1 — Redis, the infrastructure ✅ (done 2026-12-06)

_Goal: learn what Redis is and get it running. No Python changes._

- Add a `redis` service to `docker-compose.yml` (image `redis:7-alpine`, host port 6379, healthcheck `redis-cli ping`).
- Start it and prove it answers PONG.
- **Learn:** Redis is a separate in-memory store; it is not a replacement for Postgres. It will hold queue, presence, pub/sub and rate-limit keys that are allowed to disappear on restart.
- **Verify:** `docker compose up -d redis` then `docker exec chatter-redis-1 redis-cli ping` → `PONG`.

## Step 2 — Talk to Redis from Python ✅ (done 2026-12-06)

- Install `redis` (async client) into `chatter/venv`.
- Add `db/redis.py` (connection URL + `check_redis()`) and `GET /redis-check`.
- Add a test that does not need a live Redis (injected fake), so the suite stays fast.
- **Learn:** connection pools, async clients, and why health checks are separate from liveness.
- **Verified 2026-12-06:** `8 passed`; `python -m scripts.redis_smoke` → `Health: PONG`,
  `Retrieved value: Hello Redis`; live `GET /redis-check` → `{"redis":"PONG"}`.
- Fixed during review: health check raises instead of returning "unavailable" with HTTP 200;
  `test_redis.py` is now a real pytest test with a fake, and the manual script moved to
  `scripts/redis_smoke.py`.

## Step 3 — Freeze the WS contract 🚧 (current)

- `docs/PROTOCOL.md` v0.1 → v1 (we already have the draft; confirm the first events we will support).
- `realtime/envelope.py`: `{type, seq, payload}` Pydantic models + encode/decode.
- Unit tests for valid/invalid frames.
- **Learn:** contract-first development, why every frame has a sequence number.

## Step 4 — First WebSocket endpoint ⬜

- `WS /ws` in the current app (single service for now; splitting is Step 10).
- Authenticate by the **same `chatter_session` cookie**; unknown session → close `4002`.
- `hello` → `hello.ack`, `ping` → `pong`, malformed/unknown → `error` (socket stays open), duplicate socket → close `4005`.
- Verify with a small Python client script using the installed `websockets` package.
- **Learn:** HTTP upgrade handshake, cookie parsing inside a socket, receive/send loop.

## Step 5 — Two clients, one room (in memory) ⬜

- In-process registry `match_id → set[WebSocket]`.
- `chat.message` → `ack` to sender + broadcast to both; `chat.typing` to partner only.
- **Learn:** fanout, idempotency with `client_msg_id`, why state in memory is only temporary.

## Step 6 — Redis pub/sub (cross-instance) ⬜

- Publish each inbound event to `room:{match_id}`; each socket subscribes and forwards to its local clients.
- **Learn:** why two realtime instances can serve partners on different pods; no pod owns the conversation.

## Step 7 — Matchmaking + presence in Redis ⬜

- Queue = sorted set scored by wait time → longest waiter first.
- Presence = keys with TTL; `queue.join/leave`, `queue.matched`, `presence.update`.
- **Learn:** ZSETs, TTL expiry, atomic `ZPOPMIN`/Lua-style operations.

## Step 8 — Reconnect, skip, idempotency, rate limits ⬜

- Replay buffer (last 200 messages), 30s grace, `last_seq`, close codes, Redis `INCR`+`EXPIRE` limits.
- **Learn:** at-least-once delivery and how clients dedupe.

## Step 9 — Split the realtime service ⬜

- Second FastAPI app (`realtime`) with its own entry point, shared envelope package, Nginx/Caddy `/ws` upgrade.
- **Learn:** ADR 0001 — independent scaling/deploys.

## Step 10+ — Product blocks ⬜

- Games (server-authoritative), photos + presigned URLs + RabbitMQ moderation, report/block, Freedom Wall, Jellykit-style UI polish (`tokens.css`), HTTPS + deploy.
- Follow `reference/docs/blocks.md` acceptance criteria for Blocks 5–8 once we get here.

---

## Definition of done for every step

1. Code read before edited.
2. Doc/README updated if behaviour changed.
3. A real command run and its output shown.
4. Next step explained **before** it is implemented.
