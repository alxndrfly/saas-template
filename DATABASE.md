# Database — PostgreSQL

Plain SQL migrations, no ORM. Postgres is expected to run on the **host**;
containers reach it via `host.docker.internal` (see `docker-compose.yml`).

## Connection

The backend connects through `DATABASE_URL` using psycopg2 with a
`RealDictCursor` (rows behave like dicts). `get_db()` in `backend/database.py`
is a context manager that commits on success and rolls back on error.

Host-side inspection:

```bash
sudo -u postgres psql -d app_db -c "SELECT email, role, created_at FROM users ORDER BY created_at DESC;"
```

## Tables

### `users`
| Column | Type | Notes |
| --- | --- | --- |
| `id` | UUID | PK, `gen_random_uuid()` |
| `email` | varchar | unique |
| `password_hash` | varchar | bcrypt |
| `first_name`, `last_name` | varchar | nullable |
| `role` | varchar | `free` \| `trial` \| `pro` \| `admin` \| `expired` |
| `trial_ends_at` | timestamptz | nullable |
| `stripe_customer_id` | varchar | nullable, unique |
| `email_confirmed` | boolean | default false |
| `created_at`, `updated_at` | timestamptz | |

### `sessions` — single active session per user
`user_id`, `token_hash` (SHA-256 of JWT), `last_seen`, `revoked`,
`revoked_reason` (`new_login` \| `logout` \| `password_reset`).

### `email_confirmation_tokens` / `password_reset_tokens`
Confirmation tokens stored raw (soft verification, 24h TTL). Reset tokens stored
**hashed** (`token_hash`, 1h TTL). Both have `used_at`.

### `jobs` — usage + cost analytics
`user_id` (FK, `ON DELETE SET NULL`), `feature`, `status`, `units`,
`input_tokens`, `output_tokens`, `cost_total`, `processing_seconds`,
`created_at`, `completed_at`. Written by `save_job()`; rolled up by
`/admin/metrics`. Add columns here when a feature needs to count more.

### `subscriptions` — Stripe mirror
`user_id` (FK), `stripe_subscription_id` (unique), `stripe_price_id`, `status`
(`active`/`trialing`/`past_due`/...), `current_period_end`,
`cancel_at_period_end`. Kept in sync by the Stripe webhook.

## Migrations

Live in `backend/migrations/`, numbered, applied in order. See
`backend/migrations/README.md` for the apply + grant commands.

| File | Creates |
| --- | --- |
| `001_create_users.sql` | `users` |
| `002_create_sessions.sql` | `sessions` |
| `003_create_email_tokens.sql` | confirmation + reset token tables |
| `004_create_jobs.sql` | `jobs` |
| `005_create_subscriptions.sql` | `subscriptions` |

**Adding a migration:** create `006_*.sql` (idempotent — use `IF NOT EXISTS`),
apply it, grant the app user on new tables/sequences, then document it here.

## Grants reminder

The app connects as a non-superuser. After any new table:

```bash
sudo -u postgres psql -d app_db -c \
  "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;"
sudo -u postgres psql -d app_db -c \
  "GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;"
```
