# SaaS Template

A clonable, production-shaped starting point for building an AI SaaS. It gives
you everything that's the same across products — auth, billing, email, an AI
job pipeline, and deployment — so you only write the part that's unique.

**→ Read [`START_HERE.md`](./START_HERE.md) first.**

## Stack

| Layer | Tech |
| --- | --- |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, HeroUI |
| Backend | Python 3.11, FastAPI, Uvicorn |
| Database | PostgreSQL (psycopg2) |
| Auth | JWT + bcrypt + single-session + heartbeat |
| Billing | Stripe (checkout, portal, webhooks) |
| AI | OpenAI / GPT (one-shot + streaming) |
| Email | Resend transactional emails |
| Infra | Docker, Caddy (auto-HTTPS reverse proxy) |

## What's included

- Email/password auth with email confirmation and password reset
- One active session per user, enforced via a 5-second heartbeat
- A single "Pro" Stripe subscription with a licence wall for free/expired users
- A job → Server-Sent Events pipeline with a working example feature (`/generate`)
- Transactional emails (welcome, confirm, reset, payment, cancellation)
- A simple landing page, login/register/forgot flows, and an app shell
- Admin usage/cost metrics endpoint
- Dockerfiles, a Caddyfile, and docker-compose for one-command deployment

## What's intentionally generic

The example "Generate" feature, the landing page copy, the single-plan billing,
and the brand colors are all placeholders. Swap them for your real product —
the architecture stays.

## Docs

`AGENTS.md` · `FRONTEND.md` · `BACKEND.md` · `DATABASE.md` · `STRIPE.md` ·
`APPFEATURES.md` · `MARKETING.md`
