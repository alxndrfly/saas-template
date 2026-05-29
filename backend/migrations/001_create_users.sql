-- 001 — users: accounts and access state.
-- gen_random_uuid() is built in on PostgreSQL 13+. On older versions run:
--   CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS users (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email              VARCHAR(255) UNIQUE NOT NULL,
    password_hash      VARCHAR(255) NOT NULL,
    first_name         VARCHAR(100),
    last_name          VARCHAR(100),
    -- free | trial | pro | admin | expired
    role               VARCHAR(20) NOT NULL DEFAULT 'free',
    trial_ends_at      TIMESTAMPTZ,
    stripe_customer_id VARCHAR(64) UNIQUE,
    email_confirmed    BOOLEAN NOT NULL DEFAULT FALSE,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);
