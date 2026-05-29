# Backend — FastAPI

```
backend/
├── main.py                 # app entry: CORS, routers, /health, example feature, admin
├── requirements.txt
├── runtime.txt             # python version
├── Dockerfile
├── .env.example            # copy to .env (never commit .env)
├── backend/
│   ├── database.py         # get_db() context manager + save_job()
│   ├── auth.py             # JWT + bcrypt + single session + email/password flows
│   ├── stripe_router.py    # checkout / portal / status / webhook
│   ├── jobs.py             # in-memory job store + SSE bridge + example runner
│   ├── ai.py               # OpenAI/GPT wrapper (one-shot + streaming + costing)
│   ├── limiter.py          # slowapi limiter
│   └── emails/             # Resend layer: base shell, templates, senders
└── migrations/             # plain SQL, applied in order
```

## Run locally (reference only — see START_HERE.md)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill it in
uvicorn main:app --reload --port 8000
```

## The feature pattern

Every processing feature follows the same four steps:

```
POST /jobs/new            -> { job_id }
POST /<feature>/commit    -> schedules the runner as a background task
GET  /<feature>/stream    -> Server-Sent Events: started, queued, progress, result, error, done
```

`/generate/*` is a working example (streams a GPT completion and records the job).
Copy `run_generation` in `backend/jobs.py` and add a matching commit/stream pair
in `main.py` for each real feature.

## Auth model

- JWT in `Authorization: Bearer`, validated against a single active `sessions` row.
- `get_current_user` — any logged-in user.
- `require_admin` — admin only.
- `check_user_can_process` — paid/trial/admin only (or a valid `API_KEY`); this is
  the server-side licence wall.

See `../BACKEND.md` and `../DATABASE.md` for the full reference.
