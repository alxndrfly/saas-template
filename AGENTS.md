# AGENTS.md — SaaS Template

Root instruction file for AI coding agents working in this repository. It is a
**generic SaaS skeleton** meant to be cloned and turned into a specific product.

> First time here? Read `START_HERE.md`. It tells you what to ask the user before
> writing any feature code, and how to bring the stack up.

## What this is

A production-shaped starting point with the cross-cutting concerns already built:

- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS + HeroUI
- **Backend**: FastAPI (Python 3.11) + PostgreSQL (psycopg2)
- **Auth**: JWT + bcrypt + single active session + heartbeat
- **Billing**: Stripe checkout / portal / webhook (one "Pro" plan)
- **AI**: OpenAI/GPT wrapper with one-shot + streaming helpers
- **Email**: Resend transactional layer (welcome, confirm, reset, billing)
- **Jobs**: in-memory job store + Server-Sent Events streaming pipeline
- **Infra**: per-service Dockerfiles, a Caddy reverse proxy, docker-compose

## Communication & language

- Communicate with the user in English.
- App-facing copy ships in English as placeholder text. **Ask the user which
  language the product UI should use**, then write all UI labels, buttons,
  emails, and helper text in that language consistently. Proofread non-English
  copy for grammar and accents before output.

## Operating rules

- Keep changes simple and scoped to what the user asked for. If a request is
  ambiguous or needs more than described, ask before coding.
- This is a template: prefer extending the existing patterns over inventing new
  architecture. The example `generate` feature is the reference shape.
- Replace placeholders (`REPLACE_ME`, `PLACEHOLDER`, `yourdomain.com`) as you go.
- Never print or commit secrets. Real `.env` files are git-ignored; only
  `.env.example` placeholders belong in version control.
- Don't make destructive file/infra changes unless explicitly asked.
- After meaningful changes, run the relevant verification commands (below) and
  update the matching doc.

## Reference documents

| Document | Purpose |
| --- | --- |
| `START_HERE.md` | Setup + the agent kickoff checklist |
| `FRONTEND.md` | React app architecture, routing, auth UX, styling |
| `BACKEND.md` | FastAPI architecture, auth/session, job/SSE pipeline, AI, email |
| `DATABASE.md` | PostgreSQL schema, migrations, grants |
| `STRIPE.md` | Subscription/billing model and webhook sync |
| `APPFEATURES.md` | Feature-by-feature functional reference (fill in per product) |
| `MARKETING.md` | Positioning / copy guidelines (optional) |

## Project structure

```text
saas_template/
├── frontend/   # React + TS + Vite + Tailwind + HeroUI
│   └── src/{pages,components,context,contexts,hooks,lib}
└── backend/    # FastAPI
    ├── main.py
    ├── backend/{auth,stripe_router,jobs,ai,database,limiter}.py + emails/
    └── migrations/   # plain SQL, applied in order
```

## Key patterns

- **Feature pipeline**: `POST /jobs/new` → `POST /<feature>/commit` →
  `GET /<feature>/stream` (SSE: `started`, `queued`, `progress`, `result`,
  `error`, `done`). Copy `run_generation` (`backend/jobs.py`) + `GenerateTool`
  (`frontend/.../DashboardPage.tsx`) for each new feature.
- **Access control**: `check_user_can_process` is the server-side licence wall;
  `free`/`expired` users are blocked, `LicenseWall.tsx` is the client mirror.
- **Single session**: one active JWT per user; the frontend heartbeats every 5s
  and shows `SessionRevokedModal` if revoked.
- **Costing**: finished jobs are written to the `jobs` table via `save_job()`;
  `/admin/metrics` rolls them up.

## Verification

Run after non-trivial changes; skip for tiny copy tweaks.

- Frontend: `cd frontend && npm run build` and `npm run lint`
- Backend: `cd backend && python3 -m compileall main.py backend`
- DB/migrations: apply the SQL and confirm grants (see `DATABASE.md`).

## Documentation rules

After a major change, update the matching doc:

| Change | Update |
| --- | --- |
| Frontend / UI / routing / billing UI | `FRONTEND.md` |
| Backend / auth / API / jobs / email | `BACKEND.md` |
| Feature behavior / inputs / outputs | `APPFEATURES.md` |
| Schema / migrations / grants | `DATABASE.md` |
| Billing / subscriptions / webhooks | `STRIPE.md` |

## Environment variables

See `backend/.env.example` and `frontend/.env.example` for the full, commented
lists. Never hardcode these values in code.
