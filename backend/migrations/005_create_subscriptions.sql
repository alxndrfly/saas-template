-- 005 — subscriptions: local mirror of each user's Stripe subscription.
-- The webhook keeps this in sync; the app reads it for access decisions.

CREATE TABLE IF NOT EXISTS subscriptions (
    id                     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id                UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    stripe_subscription_id VARCHAR(64) UNIQUE NOT NULL,
    stripe_price_id        VARCHAR(64),
    -- active | trialing | past_due | unpaid | incomplete | canceled
    status                 VARCHAR(20) NOT NULL,
    current_period_end     TIMESTAMPTZ,
    cancel_at_period_end   BOOLEAN NOT NULL DEFAULT FALSE,
    created_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at             TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON subscriptions (user_id);
