-- 004 — jobs: one row per processing run, for usage + cost analytics.
-- Keep this generic. `feature` names the tool; `units` is whatever you count
-- per run (documents, articles, images...). Add columns as features need them.

CREATE TABLE IF NOT EXISTS jobs (
    id                 SERIAL PRIMARY KEY,
    user_id            UUID REFERENCES users(id) ON DELETE SET NULL,
    feature            VARCHAR(50) NOT NULL,
    status             VARCHAR(20) NOT NULL DEFAULT 'completed',
    units              INTEGER NOT NULL DEFAULT 0,
    input_tokens       INTEGER NOT NULL DEFAULT 0,
    output_tokens      INTEGER NOT NULL DEFAULT 0,
    cost_total         NUMERIC(10,6) NOT NULL DEFAULT 0,
    processing_seconds NUMERIC NOT NULL DEFAULT 0,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at       TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_jobs_user_id ON jobs (user_id);
CREATE INDEX IF NOT EXISTS idx_jobs_feature ON jobs (feature);
CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs (created_at);
