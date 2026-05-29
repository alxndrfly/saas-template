"""
API entrypoint.

Wires CORS, the rate limiter, and the auth + stripe routers, then exposes:
  - GET  /health
  - POST /jobs/new
  - POST /generate/commit   (example feature — replace with yours)
  - GET  /generate/stream   (SSE)
  - GET  /admin/metrics     (admin-only usage/cost rollup)

The example "generate" feature shows the full job→SSE→GPT→DB pipeline. Copy it
for each real feature you add (see backend/jobs.py).
"""
import os
import uuid
import asyncio

from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from backend.limiter import limiter
from backend.auth import (
    router as auth_router,
    get_current_user,
    require_admin,
    check_user_can_process,
)
from backend.stripe_router import router as stripe_router
from backend.jobs import job_store, run_generation, sse_event_generator
from backend.database import get_db

app = FastAPI(title="SaaS Template API")

# CORS — comma-separated origins from env, defaults to local Vite dev server.
ALLOWED_ORIGINS = [
    o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(auth_router)
app.include_router(stripe_router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/jobs/new")
def new_job(user: dict = Depends(get_current_user)):
    """Reserve a job id and create its event queue."""
    job_id = str(uuid.uuid4())
    job_store.create_job(job_id)
    return {"job_id": job_id}


# ===================== example feature: text generation =====================

class GenerateRequest(BaseModel):
    job_id: str
    prompt: str
    system: str = "You are a helpful assistant."


@app.post("/generate/commit")
async def generate_commit(
    data: GenerateRequest,
    user: dict | None = Depends(check_user_can_process),
):
    """Kick off the generation job in the background; the client then opens the stream."""
    if job_store.get_queue(data.job_id) is None:
        raise HTTPException(status_code=404, detail="job_id inconnu")
    user_id = str(user["id"]) if user else None
    asyncio.create_task(run_generation(data.job_id, user_id, data.prompt, data.system))
    return {"ok": True}


@app.get("/generate/stream")
async def generate_stream(job_id: str = Query(...), token: str = Query("")):
    """
    SSE stream for a job. EventSource cannot send headers, so the JWT comes in as
    `token=`. We validate it here before streaming.
    """
    from backend.auth import get_current_user as _gcu
    from fastapi.security import HTTPAuthorizationCredentials

    try:
        _gcu(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
    except HTTPException:
        raise HTTPException(status_code=401, detail="Non authentifié")

    return StreamingResponse(
        sse_event_generator(job_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "Connection": "keep-alive"},
    )


# ===================== admin =====================

@app.get("/admin/metrics")
def admin_metrics(user: dict = Depends(require_admin)):
    """Simple usage/cost rollup from the jobs table."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS users FROM users")
            users = cur.fetchone()["users"]
            cur.execute(
                "SELECT COUNT(*) AS runs, COALESCE(SUM(cost_total),0) AS cost "
                "FROM jobs"
            )
            jobs = cur.fetchone()
            cur.execute(
                "SELECT feature, COUNT(*) AS runs, COALESCE(SUM(cost_total),0) AS cost "
                "FROM jobs GROUP BY feature ORDER BY runs DESC"
            )
            by_feature = cur.fetchall()
    return {
        "users": users,
        "total_runs": jobs["runs"],
        "total_cost_usd": float(jobs["cost"]),
        "by_feature": [dict(r) for r in by_feature],
    }
