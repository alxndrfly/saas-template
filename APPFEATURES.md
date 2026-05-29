# App Features

Functional reference for the product's tools. **Fill this in per product** —
right now it documents only the example feature that ships with the skeleton.

Every processing feature should reuse the shared pipeline:

```text
POST /jobs/new -> POST /<feature>/commit -> GET /<feature>/stream (SSE)
```

---

## Example: Generate (`generation`)

A reference text-generation tool that proves the full stack end to end. Replace
or rename it for your first real feature.

| Aspect | Detail |
| --- | --- |
| Surface | `/app` (the `GenerateTool` in `DashboardPage.tsx`) |
| Input | a free-text `prompt` (+ optional `system` instruction) |
| Processing | streams a GPT completion via `backend/ai.py` `stream_text()` |
| Output | streamed text rendered live, accumulated from `progress` events |
| Backend runner | `run_generation` in `backend/jobs.py` |
| Saved as | `feature='generation'` in the `jobs` table (tokens + cost) |
| Access | paid/trial/admin only (`check_user_can_process`) |

---

## Template for a new feature

When you add a feature, document it like this:

### <Feature name> (`<feature_key>`)

- **Surface**: route / page id.
- **Input**: what the user provides (text, files, options) and limits.
- **Processing**: models/APIs used, any concurrency notes.
- **Output**: what the user gets and how it's delivered.
- **Saved as**: `jobs.feature` value and which `units` it counts.
- **Access**: which roles may use it.

Keep this file in sync as features land — it's the human-readable map of what the
product actually does.
