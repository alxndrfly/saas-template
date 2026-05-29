# Backend — FastAPI

Service in `backend/`. Memory-first, no ORM, plain SQL migrations.

## Layout

| File | Responsibility |
| --- | --- |
| `main.py` | App, CORS, routers, `/health`, example feature, `/admin/metrics` |
| `backend/auth.py` | JWT + bcrypt, single session, register/login/me/logout, email confirm, password reset, access guards |
| `backend/stripe_router.py` | Checkout, portal, status, webhook sync |
| `backend/jobs.py` | In-memory job store, SSE bridge, example runner |
| `backend/ai.py` | OpenAI/GPT wrapper (one-shot + streaming + cost estimate) |
| `backend/database.py` | `get_db()` context manager + `save_job()` |
| `backend/limiter.py` | slowapi limiter |
| `backend/emails/` | Resend layer: `base` (shell + send), `templates`, `senders` |

## App setup (`main.py`)

- CORS origins come from `ALLOWED_ORIGINS` (comma-separated env).
- Routers mounted: `auth_router`, `stripe_router`.
- `slowapi` limiter registered with a 429 handler.

## Auth & access control

Two ways to authenticate:

| Mechanism | Used for |
| --- | --- |
| JWT Bearer | All normal frontend calls |
| `X-Api-Key` (`API_KEY`) | Server-to-server / tooling bypass on feature endpoints |

Dependency guards in `auth.py`:

- `get_current_user` — valid JWT **and** a live (non-revoked) session row.
- `require_admin` — `role == 'admin'`.
- `check_user_can_process` — valid `API_KEY`, or a JWT whose role is in
  `{trial, pro, admin}`. `free`/`expired` get `402 LICENCE_REQUIRED`.

Roles: `free`, `trial`, `pro`, `admin`, `expired`. `_sync_trial_status()`
demotes an expired trial to `expired` on read. The Stripe webhook is the only
thing that promotes a user to `pro` (or demotes to `expired`); it never
overwrites `admin`.

## Session model

`sessions` stores `user_id`, SHA-256 `token_hash`, `last_seen`, `revoked`,
`revoked_reason`. Login revokes older sessions (`new_login`); logout and password
reset revoke too. `get_current_user` rejects revoked/missing sessions with
`401 SESSION_REVOKED` and bumps `last_seen`. The frontend heartbeats every 5s.

Login conflict: if a session was active within `SESSION_CONFLICT_WINDOW_HOURS`,
`POST /auth/login` returns `{ conflict: true }` unless called with `?force=true`.

## Account lifecycle

- **Register** → creates a `free` user, a session, sends welcome + confirmation.
- **Email confirmation** is soft: surfaced in the UI, does not block access.
- **Password reset** uses tokens hashed at rest (1-hour TTL) and revokes all
  sessions on success.
- Rate limits: login `5/min`, forgot-password `3/min`, reset-password `5/min`.

## Job pipeline & SSE

Every processing feature follows:

```text
POST /jobs/new            -> { job_id }, creates an asyncio queue
POST /<feature>/commit    -> schedules the runner as a background task
GET  /<feature>/stream    -> SSE: started, queued, progress, result, error, done
```

`backend/jobs.py` keeps one `asyncio.Queue` per job. Blocking work (LLM calls)
runs in a worker thread and pushes events back with `push_threadsafe`. A
`Semaphore(MAX_CONCURRENT_JOBS)` gates heavy work; queued jobs emit a `queued`
event. SSE responses send a buffering-defeating preamble, 1s heartbeats, and
`X-Accel-Buffering: no`.

`EventSource` cannot send headers, so the stream endpoint takes the JWT as a
`token=` query param and validates it before streaming.

**Add a feature:** copy `run_generation` in `jobs.py`, then add a `/<feature>/commit`
+ `/<feature>/stream` pair in `main.py`. Record finished runs with `save_job()`.

## AI calls (`backend/ai.py`)

- `generate_text(prompt, system, model)` — one-shot, returns text + token usage + cost.
- `stream_text(...)` — generator yielding `("delta", text)` chunks then
  `("usage", {...})`; feeds SSE `progress` events.
- `estimate_cost()` uses the `PRICING` table — keep it current for your models.

## Email (`backend/emails/`)

`base.send_email()` wraps Resend and a shared HTML `shell()`. `templates.py`
builds each message; `senders.py` exposes stable functions (`send_welcome_email`,
`send_confirmation_email`, `send_password_reset_email`, `send_payment_success_email`,
`send_subscription_cancelled_email`). Without `RESEND_API_KEY` set, sends log
instead of failing — handy in dev. Auth/billing flows call senders through a
`_safe_send` wrapper so a provider hiccup never breaks the request.

## Admin

`GET /admin/metrics` (admin only) rolls up the `jobs` table: user count, total
runs, total cost, and a per-feature breakdown.

## Environment

See `backend/.env.example`. Key vars: `DATABASE_URL`, `JWT_SECRET`, `API_KEY`,
`OPENAI_API_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_PRO`,
`RESEND_API_KEY`, `EMAIL_FROM`, `FRONTEND_URL`, `ALLOWED_ORIGINS`.

## Verify

```bash
cd backend && python3 -m compileall main.py backend
```
