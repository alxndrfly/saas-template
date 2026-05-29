# START HERE

This is a **generic SaaS skeleton**: a React + TypeScript + Vite + Tailwind +
HeroUI frontend, a FastAPI backend, PostgreSQL, Stripe billing, OpenAI/GPT
calls, transactional email, and a job→SSE streaming pipeline — with auth,
sessions, email confirmation, and password reset already wired.

Clone it, point it at your services, and build your specific product on top.
Nothing here is installed or running yet; this is source you copy and bring up
yourself.

---

## 1. For the AI coding agent reading this

You are starting a brand-new SaaS from this skeleton. Before writing feature
code, **ask the user**:

1. **What is the product?** One sentence: who it's for and what it does.
2. **Product name + domain(s)?** (used in copy, emails, Caddy, env).
3. **UI language?** (the placeholder copy is in English — switch if needed).
4. **What are the core features?** Each feature that does AI/processing work
   should reuse the job→SSE pipeline (see the `/generate` example).
5. **Billing model?** This skeleton ships one flat "Pro" plan. Confirm price,
   and whether they need tiers/seats/metered usage later.

Then:

- Replace every `REPLACE_ME` / `PLACEHOLDER` / `yourdomain.com` token.
- Rename the example `generation` feature to the real first feature, or add new
  ones beside it by copying `run_generation` (backend) + `GenerateTool` (frontend).
- Update the docs (`AGENTS.md`, `FRONTEND.md`, `BACKEND.md`, `DATABASE.md`,
  `STRIPE.md`, `APPFEATURES.md`) to describe the real product as you build.
- Keep the architecture and conventions already documented; don't rebuild them.

The skeleton is intentionally small and readable so you can extend it safely.

---

## 2. Repository layout

```
saas_template/
├── START_HERE.md          # this file
├── AGENTS.md / CLAUDE.md  # agent instructions (CLAUDE.md imports AGENTS.md)
├── README.md
├── FRONTEND.md BACKEND.md DATABASE.md STRIPE.md APPFEATURES.md MARKETING.md
├── docker-compose.yml     # caddy + frontend + backend
├── caddy/Caddyfile        # reverse proxy + TLS + SSE headers
├── frontend/              # React + TS + Vite + Tailwind + HeroUI
└── backend/               # FastAPI + PostgreSQL + Stripe + OpenAI + Resend
```

---

## 3. Prerequisites on a fresh VPS / environment

Install these (commands are Debian/Ubuntu examples; adapt to your OS):

```bash
# Node.js 20+ (frontend build)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Python 3.11+ (backend)
sudo apt-get install -y python3 python3-venv python3-pip

# PostgreSQL 14+ (database, on the host)
sudo apt-get install -y postgresql

# Docker + Compose plugin (production deployment)
# https://docs.docker.com/engine/install/
```

---

## 4. Create the database

```bash
sudo -u postgres psql <<'SQL'
CREATE DATABASE app_db;
CREATE USER app_user WITH PASSWORD 'change-me';
GRANT ALL PRIVILEGES ON DATABASE app_db TO app_user;
SQL

# Apply schema migrations (in order)
cd backend
for f in migrations/0*.sql; do
  sudo -u postgres psql -d app_db -f "$f"
done

# Let the app user use the new tables/sequences
sudo -u postgres psql -d app_db -c \
  "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;"
sudo -u postgres psql -d app_db -c \
  "GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;"
```

Make yourself an admin once you've registered in the app:

```bash
sudo -u postgres psql -d app_db -c \
  "UPDATE users SET role = 'admin' WHERE email = 'you@example.com';"
```

---

## 5. Configure environment

```bash
cp backend/.env.example backend/.env       # fill every value
cp frontend/.env.example frontend/.env     # set VITE_API_URL
```

Get the keys you need: a Postgres `DATABASE_URL`, a random `JWT_SECRET`
(`openssl rand -hex 32`), an `OPENAI_API_KEY`, Stripe keys + a Pro price id,
and a Resend API key + verified `EMAIL_FROM`. Each is described inline in
`backend/.env.example`. **Never commit the real `.env` files.**

---

## 6a. Run locally (development)

Two terminals:

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev          # http://localhost:5173
```

For Stripe webhooks locally, run `stripe listen --forward-to
localhost:8000/stripe/webhook` and put the printed signing secret in
`STRIPE_WEBHOOK_SECRET`.

---

## 6b. Run in production (Docker + Caddy)

1. Edit `caddy/Caddyfile`: set your apex domain (frontend) and `api.` subdomain.
2. Point both DNS records at the server.
3. Make sure `frontend/.env` `VITE_API_URL` is your public API URL (it's baked
   in at build time).
4. Bring it up:

```bash
docker compose up -d --build
```

Caddy obtains TLS certificates automatically. Update Stripe's webhook endpoint
to `https://api.yourdomain.com/stripe/webhook`.

---

## 7. Verify

```bash
# Backend syntax check (no install needed)
cd backend && python3 -m compileall main.py backend

# Frontend typecheck + build
cd frontend && npm run build && npm run lint
```

Then: register an account, confirm email, start checkout with a Stripe test
card (`4242 4242 4242 4242`), and run the example **Generate** tool to confirm
the job→SSE→GPT pipeline works end to end.

---

## 8. Where to go next

- Add features → copy the `/generate` pattern (`BACKEND.md` + `FRONTEND.md`).
- Evolve the schema → add a numbered migration (`backend/migrations/README.md`).
- Grow billing → start from `STRIPE.md`; the reference app it came from supports
  seats/tiers if you need that later.
- Keep the docs current as the product takes shape.
