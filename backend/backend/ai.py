"""
Thin wrapper around the OpenAI Chat Completions API.

This is the single place that talks to GPT models. Feature code calls
`generate_text()` (one-shot) or `stream_text()` (token stream for SSE) and gets
back the text plus token usage so jobs can be costed in the database.

Model IDs and prices are constants you can tune. Keep this provider-agnostic in
spirit: if you switch to another LLM, only this file changes.
"""
import os
from openai import OpenAI

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

DEFAULT_MODEL = "gpt-4o-mini"

# USD per 1M tokens. Update to match current pricing for your chosen models.
PRICING = {
    "gpt-4o":      {"input": 2.50, "output": 10.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
}

_client: OpenAI | None = None


def client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=OPENAI_API_KEY)
    return _client


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    p = PRICING.get(model, PRICING[DEFAULT_MODEL])
    return (input_tokens * p["input"] + output_tokens * p["output"]) / 1_000_000


def generate_text(
    prompt: str,
    system: str = "You are a helpful assistant.",
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
) -> dict:
    """One-shot completion. Returns {text, input_tokens, output_tokens, cost, model}."""
    resp = client().chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    usage = resp.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = usage.completion_tokens if usage else 0
    return {
        "text": resp.choices[0].message.content or "",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": estimate_cost(model, input_tokens, output_tokens),
        "model": model,
    }


def stream_text(
    prompt: str,
    system: str = "You are a helpful assistant.",
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
):
    """
    Generator yielding text chunks as they arrive. Use this to feed SSE
    `progress` events. Token usage is requested in the final chunk via
    stream_options so the caller can cost the run.

    Yields tuples: ("delta", text) for each chunk, then ("usage", {...}) at the end.
    """
    stream = client().chat.completions.create(
        model=model,
        temperature=temperature,
        stream=True,
        stream_options={"include_usage": True},
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    input_tokens = output_tokens = 0
    for chunk in stream:
        if chunk.usage:
            input_tokens = chunk.usage.prompt_tokens
            output_tokens = chunk.usage.completion_tokens
        if chunk.choices and chunk.choices[0].delta.content:
            yield ("delta", chunk.choices[0].delta.content)
    yield ("usage", {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": estimate_cost(model, input_tokens, output_tokens),
        "model": model,
    })
