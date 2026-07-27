# ⚒️ textforge

Mobile-first text transformation toolkit. Paste text, pick a transform, done.
No accounts, no tracking, no storage.

## Run

```bash
cd ~/textforge
uv sync
PYTHONPATH=src uv run uvicorn textforge.main:app --host 0.0.0.0 --port 8000
```

## Transforms

UPPERCASE, lowercase, Title Case, camelCase, PascalCase, snake_case,
kebab-case, URL Slug, Sort Lines, Deduplicate Lines, Reverse Lines,
Shuffle Lines, Reverse Text, Count, Base64 Encode/Decode, URL Encode/Decode,
Strip HTML.
