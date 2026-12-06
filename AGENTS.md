# Project: Chatter — working agreement

Anonymous 1:1 chat, built as a hands-on training ground. Goal: a small, solid,
production-shaped vertical slice — **not a feature dump**.

Stack: FastAPI (async) · SQLAlchemy 2 · PostgreSQL · Redis · RabbitMQ · React + TS.
UI inspiration: <https://animochat.com/> (product), <https://jellykit.site/> (styling).

## Non-negotiables

1. **One step per session.** Do not implement the next roadmap item until the current one
   is verified and the student says go. `docs/ROADMAP.md` is the ladder; never skip rungs.
2. **Explain before code.** For every step say: what we are adding, why it exists, what file
   changes, and the command that proves it works. Use small, teachable diffs.
3. **Read every file before editing it.**
4. **Layering:** router → service → store. No DB/Redis calls in routers. Sockets go through
   a service too.
5. Typed Python. Run the tests after every change. Never declare a step done on assumption.
6. **Contract-first:** `docs/PROTOCOL.md` is edited before `realtime/envelope.py`.
7. Secrets/config in env vars, never hardcoded in source.
8. No new dependencies without announcing them and installing into `chatter/venv` explicitly.
9. Update `docs/PROJECT_CONTEXT.md` and `docs/ROADMAP.md` after each step so a new search
   starts with fresh context.
10. Safety is a product requirement, not a later task: 18+ gate, minimal data, rate limits,
    report/block — never weaken them to save time.

## Current state

See `docs/PROJECT_CONTEXT.md` for the verified inventory and `docs/ROADMAP.md` for the
current step. `D:\JAYANTHCHAT\reference\` is a read-only pattern library (full docs,
router→service→repository backend, WS envelope, React frontend). Do not edit it.

## Layout we are growing into

```
backend/
  main.py             app assembly
  api/routes/         HTTP + WS entry points (thin)
  api/errors.py       one JSON error contract
  db/                 Postgres + Redis connections
  models/             SQLAlchemy tables
  schemas/            Pydantic HTTP contracts
  services/           decisions live here
  realtime/           envelope + WS protocol types
  scripts/            create_tables.py
  tests/              pytest
docs/                 context, roadmap, protocol
architecture/         target diagrams (PNG)
```
