# WebSocket protocol — v0.1 draft (source of truth)

> Change this file **before** changing `realtime/envelope.py`. Only the events marked
> "planned" are not implemented yet. We grow this document one step at a time alongside
> `ROADMAP.md`.

## Transport

- Endpoint: `WS /ws` locally (proxied as `WSS /ws` in production).
- Auth: the `HttpOnly chatter_session` cookie set by `POST /v1/sessions`. No token in the URL.
- One socket = one session. A second socket for the same session closes the first with `4005`.

## Envelope (every frame, both directions)

```json
{
  "type": "chat.message",
  "seq": 42,
  "payload": { "client_msg_id": "9f1c…", "body": "hey" }
}
```

| Field | Meaning |
|---|---|
| `type` | Event name from the tables below. Unknown types get `error` and are ignored. |
| `seq` | Monotonic counter per direction, starting at 1. Sender assigns it. |
| `payload` | Always an object, even when empty `{}`. |

Rules:

1. Acknowledged client events get `{"type":"ack","seq":<client seq>,"payload":{"for":<event type>}}` — the ack echoes the **client's** seq.
2. Server-originated events use the server's own counter. Never compare the two counters.
3. `client_msg_id` (UUID v4 from client) is the idempotency key: retries are acked again, stored once.
4. Frames larger than 16 KB are rejected. Photos use presigned URLs, never WS.
5. Unknown fields are ignored; missing required fields produce `error` with `VALIDATION_ERROR`.

## Client → server

| Event | Payload | Ack | Status | Notes |
|---|---|---|---|---|
| `hello` | `{last_match_id?, last_seq?}` | yes | planned (Step 4) | Must be first frame. |
| `ping` | `{}` | no | planned (Step 4) | Every 25s; idle >60s closes `4001`. |
| `queue.join` | `{preferences:{language,mode,interests[]}}` | yes | planned (Step 7) | Leaves current match first. |
| `queue.leave` | `{}` | yes | planned (Step 7) | |
| `queue.skip` | `{}` | yes | planned (Step 8) | Ends match, re-queues. |
| `chat.message` | `{client_msg_id, body}` | yes | planned (Step 5) | `body` 1–2000 chars, plain text only. |
| `chat.typing` | `{is_typing}` | no | planned (Step 5) | Client throttles to 1 per 2s. |
| `chat.reconnect` | `{match_id, last_seq}` | yes | planned (Step 8) | 30s grace. |
| `chat.leave` | `{}` | yes | planned (Step 5) | Ends match for both. |

Later events (games, photos, report, block) are described in `D:\JAYANTHCHAT\reference\docs\protocol.md` and will be copied here when their step begins.

## Server → client

| Event | Payload | Status | Notes |
|---|---|---|---|
| `hello.ack` | `{session_id, server_ts, resumed_match?}` | planned (Step 4) | |
| `pong` | `{}` | planned (Step 4) | |
| `ack` | `{for, accepted?, server_seq?}` | planned (Step 4) | Echo of client `seq`. |
| `queue.joined` | `{position, estimated_wait_s}` | planned (Step 7) | |
| `queue.matched` | `{match_id, partner:{display_name,is_online}, server_ts}` | planned (Step 7) | |
| `chat.message` | `{message_id, server_seq, client_msg_id, sender, body, ts}` | planned (Step 5) | Sent to both sides. |
| `chat.typing` | `{is_typing}` | planned (Step 5) | Partner only. |
| `presence.update` | `{is_online, grace_left_s?}` | planned (Step 7) | |
| `chat.ended` | `{reason, by}` | planned (Step 8) | `skip`, `leave`, `timeout`, `blocked`, `reported`, `shutdown`. |
| `chat.replay` | `{messages:[...], last_seq}` | planned (Step 8) | Reconnect only. |
| `error` | `{code, message, retryable, for_seq?}` | planned (Step 4) | Never closes unless fatal. |

## Error codes

| Code | Retryable | Meaning |
|---|---|---|
| `VALIDATION_ERROR` | no | Bad frame shape or field. |
| `UNKNOWN_EVENT` | no | Type not in this spec. |
| `RATE_LIMITED` | yes | Too many events. |
| `NOT_IN_QUEUE` | no | `queue.leave` without a join. |
| `ALREADY_MATCHED` | no | Cannot queue while matched. |
| `NO_MATCH` | no | Reconnect target gone. |
| `STALE_SEQ` | no | Replay point too old. |
| `FORBIDDEN` | no | Not a participant. |
| `INTERNAL` | yes | Unexpected server error. |

## Close codes

| Code | Meaning |
|---|---|
| `4001` | Idle timeout. |
| `4002` | Session expired / consent withdrawn. |
| `4003` | Rate limited, reconnect later. |
| `4004` | Server shutting down — reconnect with backoff. |
| `4005` | Duplicate session socket. |
