"""
In-memory job store + SSE bridge + one example feature runner.

Pattern used by every feature (see BACKEND.md):
    POST /jobs/new            -> reserve a job_id, create its event queue
    POST /<feature>/commit    -> schedule the runner as a background task
    GET  /<feature>/stream    -> Server-Sent Events read from the job's queue

The runner does blocking work (LLM calls, file parsing, ...) in a worker thread
and pushes events back onto the job's asyncio queue in a thread-safe way.

Events streamed to the client: started, queued, progress, result, error, done.
Replace `run_generation` with your own feature(s); keep the streaming shape.
"""
import asyncio
from typing import Any, Optional

from .ai import stream_text
from .database import save_job

# How many heavy jobs may run at once. Tune per workload / provider limits.
MAX_CONCURRENT_JOBS = 2
_semaphore = asyncio.Semaphore(MAX_CONCURRENT_JOBS)

# Sentinel pushed onto a queue to signal the SSE generator to stop.
_DONE = object()


class JobStore:
    """One asyncio.Queue per job id."""

    def __init__(self) -> None:
        self._queues: dict[str, asyncio.Queue] = {}

    def create_job(self, job_id: str) -> None:
        self._queues[job_id] = asyncio.Queue()

    def get_queue(self, job_id: str) -> Optional[asyncio.Queue]:
        return self._queues.get(job_id)

    async def push(self, job_id: str, event: dict) -> None:
        q = self._queues.get(job_id)
        if q is not None:
            await q.put(event)

    def push_threadsafe(self, loop: asyncio.AbstractEventLoop, job_id: str, event: dict) -> None:
        """Push an event onto the queue from a worker thread."""
        q = self._queues.get(job_id)
        if q is not None:
            loop.call_soon_threadsafe(q.put_nowait, event)

    async def mark_done(self, job_id: str) -> None:
        q = self._queues.get(job_id)
        if q is not None:
            await q.put(_DONE)

    def cleanup(self, job_id: str) -> None:
        self._queues.pop(job_id, None)


job_store = JobStore()


async def sse_event_generator(job_id: str):
    """Yield SSE-formatted strings for one job until the _DONE sentinel arrives."""
    import json

    queue = job_store.get_queue(job_id)
    if queue is None:
        yield _sse("error", {"msg": "Job introuvable"})
        yield _sse("done", {})
        return

    # Preamble to defeat proxy buffering.
    yield ":" + " " * 2048 + "\n\n"
    try:
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                yield ": heartbeat\n\n"  # keep the connection alive
                continue
            if event is _DONE:
                yield _sse("done", {})
                break
            yield _sse(event["event"], event)
    finally:
        job_store.cleanup(job_id)


def _sse(event: str, data: dict) -> str:
    import json
    return f"event: {event}\nretry: 2000\ndata: {json.dumps(data)}\n\n"


# ===================== example runner: text generation =====================

async def run_generation(job_id: str, user_id: Optional[str], prompt: str, system: str):
    """
    Example feature: stream a GPT completion to the client and record the job.
    Copy this shape for your own features.
    """
    loop = asyncio.get_running_loop()

    # Concurrency gate: if all slots are busy, tell the client it's queued.
    if _semaphore.locked():
        await job_store.push(job_id, {"event": "queued", "msg": "En file d'attente"})

    async with _semaphore:
        await job_store.push(job_id, {"event": "started", "msg": "Génération en cours"})
        try:
            result = await loop.run_in_executor(
                None, _blocking_generate, loop, job_id, prompt, system
            )
            await job_store.push(job_id, {"event": "result", **result})
            if user_id:
                save_job(
                    user_id=user_id,
                    feature="generation",
                    units=1,
                    input_tokens=result["input_tokens"],
                    output_tokens=result["output_tokens"],
                    cost_total=result["cost"],
                )
        except Exception as exc:  # noqa: BLE001
            await job_store.push(job_id, {"event": "error", "msg": str(exc)})
        finally:
            await job_store.mark_done(job_id)


def _blocking_generate(loop, job_id: str, prompt: str, system: str) -> dict[str, Any]:
    """Runs in a worker thread; streams chunks back via push_threadsafe."""
    text_parts: list[str] = []
    usage: dict[str, Any] = {}
    for kind, payload in stream_text(prompt, system=system):
        if kind == "delta":
            text_parts.append(payload)
            job_store.push_threadsafe(loop, job_id, {"event": "progress", "delta": payload})
        elif kind == "usage":
            usage = payload
    return {
        "text": "".join(text_parts),
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "cost": usage.get("cost", 0.0),
    }
