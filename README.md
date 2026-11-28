# Support Copilot

Classify a support ticket and **draft a grounded reply** from a knowledge base.

![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![CI](https://github.com/joshbarros/support-copilot/actions/workflows/ci.yml/badge.svg)

## What it does

- **Classify** — category (billing/account/technical/shipping) + priority, heuristically.
- **Retrieve** — the most relevant KB articles (lexical overlap).
- **Draft** — a concise reply grounded in those articles (OpenRouter), with a deterministic fallback.

## API

```
POST /triage { "text": "I was charged twice, need a refund ASAP" }
→ { classification:{category, priority}, reply, sources, mode }
```

## Run

```bash
cp .env.example .env   # optional OPENROUTER_API_KEY
uv run uvicorn app.main:app --reload --port 8000
```

Without a key it still classifies and returns the top KB article (`mode: fallback`) — never a dead end.
