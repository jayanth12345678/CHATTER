---
name: chatter-step-by-step
description: Use when working on the Chatter anonymous chat project under D:\JAYANTHCHAT\chatter — restores project context and enforces the one-small-step-at-a-time learning workflow for implementing WebSockets, Redis and the rest of the architecture.
---

# Chatter project — step-by-step build mode

The user is building an anonymous 1:1 chat site (inspired by animochat.com; styling
inspired by jellykit.site) in `D:\JAYANTHCHAT\chatter`. They are learning WebSockets and
Redis and explicitly asked to go **slowly, one small step at a time, with full clarity**.

## On every invocation

1. Read `D:\JAYANTHCHAT\chatter\docs\PROJECT_CONTEXT.md` (verified inventory of the code,
   infra and decisions), `docs\ROADMAP.md` (current step), and `docs\PROTOCOL.md` (WS contract).
2. Confirm which step is current. Do **not** jump ahead or implement later steps early.
3. Explain: what we add, why, which files change, and the exact verification command.
4. Read each file before editing. Make the smallest teachable change.
5. Run a real check (`pytest`, `docker compose ...`, `redis-cli ping`, WS client script).
6. Update the three docs with what changed, then stop and ask before the next step.
7. `D:\JAYANTHCHAT\reference\` is a read-only pattern library. Never edit it.

## Known environment

- Working dir: `D:\JAYANTHCHAT\chatter\backend`; venv: `D:\JAYANTHCHAT\chatter\venv`.
- Postgres runs in Docker on host port **5433** (`chatter-postgres-1`, healthy).
- Python 3.13.9; installed: fastapi, uvicorn, SQLAlchemy, asyncpg, pydantic, httpx,
  pytest, pytest-asyncio, websockets. Redis client is installed in Step 2.
- Run tests: from `backend/`, `..\venv\Scripts\python.exe -m pytest -q`.

## Style

Short paragraphs, plain language, one concept at a time. Show output of verification
commands. No giant dumps of code without explanation. Never say "done" without a check.
