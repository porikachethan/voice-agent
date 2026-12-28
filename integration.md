# Integration design

How the agent plugs into an existing booking platform. The platform stays the owner of bookings.

![Integration](integration.png)

| APIs | Use |
|---|---|
| `GET /visits?date=` | Read tomorrow's visits from the platform |
| `PATCH /visits/{id}` | Send back status, slot and technician, with an `Idempotency-Key` |
| `GET /slots?date=` | Check free places before offering one |
| `POST /handoffs/{id}/decision` | Human answers; the paused graph resumes |

| Webhooks | Sent by | Effect |
|---|---|---|
| `visit.created`, `visit.changed`, `visit.cancelled` | Platform | Add, update or remove a call job |
| `call.key_pressed`, `call.completed` | Telephony | Save the response, move the graph on |
| `visit.decided` | Agent | Platform shows the result |

**Tables:** the six in `setup.sql`, plus `webhook_events (event_id UNIQUE, received_at)`,
`call_jobs (visit_id, run_at, attempts, status)` and `outbox (payload, sent_at)`.

| Failure | Handling |
|---|---|
| Same webhook arrives twice | `event_id` is unique, so the second one is ignored |
| Fake webhook | Check the signature, reject if wrong |
| Platform API is down | Write the change to `outbox`, retry with growing delays |
| Call drops or nobody answers | Retry up to 2 times, then human |
| LLM is slow or down | Time out, never guess, hold the visit for a human |
| Worker crashes mid-call | Postgres checkpointer keeps the graph state; the job runs again |
| Two bookings for one place | Unique index rejects the second; offer another slot |
| Job keeps failing | Move to a failed-jobs list and alert a person |

**Privacy:** call only between agreed hours, check `do_not_call` before every dial, mask phone numbers in logs and traces.
