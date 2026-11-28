from __future__ import annotations

import os
import re

import httpx

_WORD = re.compile(r"[a-z0-9]+")

KB = [
    "Billing: refunds are processed within 5 business days to the original payment method.",
    "Account: to reset your password, use the 'Forgot password' link on the login page.",
    "Technical: if the app returns a 500 error, clear your cache and retry; if it persists, send the error code.",
    "Shipping: orders ship within 48 hours and tracking is emailed at dispatch.",
]

_CATS = {
    "billing": ["refund", "charge", "charged", "invoice", "payment", "billing"],
    "account": ["password", "login", "account", "sign", "email"],
    "technical": ["error", "bug", "crash", "500", "broken", "not working"],
    "shipping": ["ship", "delivery", "tracking", "order", "package"],
}
_URGENT = ["urgent", "asap", "immediately", "can't", "lost", "double", "twice"]


def classify(text: str) -> dict:
    t = text.lower()
    category = "other"
    for cat, kws in _CATS.items():
        if any(k in t for k in kws):
            category = cat
            break
    priority = "high" if any(w in t for w in _URGENT) else "normal"
    return {"category": category, "priority": priority}


def _retrieve(query: str, k: int = 2) -> list[str]:
    q = set(_WORD.findall(query.lower()))
    scored = []
    for i, article in enumerate(KB):
        overlap = len(q & set(_WORD.findall(article.lower())))
        if overlap:
            scored.append((overlap, i))
    scored.sort(reverse=True)
    return [KB[i] for _, i in scored[:k]]


def _llm(kb: str, text: str) -> str | None:
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return None
    try:
        with httpx.Client(timeout=30) as c:
            r = c.post(
                os.getenv("OPENROUTER_BASE", "https://openrouter.ai/api/v1")
                + "/chat/completions",
                headers={
                    "authorization": f"Bearer {key}",
                    "content-type": "application/json",
                },
                json={
                    "model": os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat"),
                    "messages": [
                        {
                            "role": "system",
                            "content": "Draft a concise, friendly support reply using only the KB. If unsure, say a teammate will follow up.",
                        },
                        {"role": "user", "content": f"KB:\n{kb}\n\nCustomer: {text}"},
                    ],
                    "temperature": 0.3,
                    "max_tokens": 250,
                },
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    except Exception:  # noqa: BLE001
        return None


def triage(text: str) -> dict:
    classification = classify(text)
    hits = _retrieve(text)
    reply = _llm("\n".join(hits), text)
    mode = "llm"
    if not reply:
        reply = (
            hits[0]
            if hits
            else "Thanks for reaching out — a teammate will follow up shortly."
        )
        mode = "fallback"
    return {
        "classification": classification,
        "reply": reply,
        "sources": hits,
        "mode": mode,
    }
