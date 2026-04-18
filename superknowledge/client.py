"""superknowledge/client.py — Marketing Executive's SK client.

Primary role while this service is a PLACEHOLDER:
  - Auto-save everything Stefan says into SK with
    applies_to=["marketing_executive", ...] so the future sub-agents
    inherit the full dictation history.
  - Load all 6 strategic informators at startup so the tone/voice the
    placeholder uses is already aligned with brand_identity, org_vision,
    business_model, etc.
"""

from __future__ import annotations

import logging
from typing import Optional

import httpx

import config

logger = logging.getLogger(__name__)

STRATEGIC_CATEGORIES = [
    "org_vision",
    "financial_context",
    "business_model",
    "brand_identity",
    "org_structure",
    "stefan_strategic_context",
]


def _configured() -> bool:
    return bool(config.SUPERKNOWLEDGE_URL) and bool(config.SUPERKNOWLEDGE_API_KEY)


def _base() -> str:
    return config.SUPERKNOWLEDGE_URL.rstrip("/")


def _auth() -> dict:
    return {"Authorization": f"Bearer {config.SUPERKNOWLEDGE_API_KEY}"}


# ── READ ────────────────────────────────────────────────────────────────

async def recall(
    query: str,
    categories: Optional[list[str]] = None,
    max_results: int = 10,
) -> list[dict]:
    """Recall SK entries scoped to `marketing_executive`."""
    if not _configured():
        return []
    payload = {
        "query": query,
        "agent": config.AGENT_NAME,
        "include_graph": False,
        "include_similar": True,
        "depth": 0,
        "max_results": max_results,
    }
    if categories:
        payload["categories"] = categories
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(f"{_base()}/api/recall", json=payload, headers=_auth())
            if r.status_code != 200:
                logger.warning(f"SK recall HTTP {r.status_code}: {r.text[:200]}")
                return []
            data = r.json() or {}
            return (
                data.get("knowledge_entries")
                or data.get("entries")
                or data.get("results")
                or []
            )
    except Exception as e:
        logger.warning(f"SK recall failed: {e}")
        return []


async def load_strategic_context() -> str:
    """Pull all 6 strategic informators at startup so the Marketing
    Executive placeholder is already aligned with brand identity + vision.
    """
    entries = await recall(
        query="marketing alignment + brand + vision + strategic context",
        categories=STRATEGIC_CATEGORIES,
        max_results=40,
    )
    if not entries:
        return ""
    chunks = []
    for e in entries:
        cat = e.get("category", "?")
        content = (e.get("content") or e.get("text") or "").strip()
        if content:
            chunks.append(f"[{cat}] {content[:1200]}")
    header = "═══ MLA STRATEGIC CONTEXT (from SuperKnowledge) ═══\n"
    return header + "\n\n".join(chunks)


# ── WRITE ───────────────────────────────────────────────────────────────

async def save_dictation(
    content: str,
    topic: str = "marketing_dictation",
    applies_to: Optional[list[str]] = None,
) -> dict:
    """Save a generic Stefan message to SK as a marketing-scoped entry.

    PLACEHOLDER behavior: every inbound Stefan message (that isn't a
    health-check or trivial ack) goes here with the default scope
    `marketing_executive` + any explicit scope signals from Stefan.
    """
    if not _configured():
        return {"skipped": True, "reason": "SK not configured"}

    payload = {
        "content": content[:5000],
        "category": "brand_identity",  # default bucket — Stefan can override
        "source_agent": "stefan",
        "metadata": {
            "recorded_by": config.AGENT_NAME,
            "topic": topic,
        },
        "applies_to": applies_to or list(config.DEFAULT_APPLIES_TO),
    }
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(f"{_base()}/api/learn", json=payload, headers=_auth())
            if r.status_code != 200:
                return {"error": f"SK learn HTTP {r.status_code}: {r.text[:200]}"}
            return r.json() or {"saved": True}
    except Exception as e:
        logger.warning(f"save_dictation failed: {e}")
        return {"error": str(e)}


async def save_strategic_informator(
    topic: str,
    content: str,
    category: str,
    applies_to: Optional[list[str]] = None,
) -> dict:
    """Save a structured Stage 5 informator — used when Stefan explicitly
    tags a dictation with a strategic category (e.g. "this is brand_identity").
    """
    if not _configured():
        return {"error": "SuperKnowledge not configured"}
    if category not in STRATEGIC_CATEGORIES:
        return {"error": f"category must be one of {STRATEGIC_CATEGORIES}"}

    payload = {
        "topic": topic,
        "content": content,
        "category": category,
        "applies_to": applies_to or ["all"],
        "source_agent": "stefan",
        "metadata": {"recorded_by": config.AGENT_NAME},
    }
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(
                f"{_base()}/api/informator/save",
                json=payload, headers=_auth(),
            )
            if r.status_code != 200:
                return {"error": f"SK save HTTP {r.status_code}: {r.text[:200]}"}
            return r.json() or {"saved": True}
    except Exception as e:
        logger.error(f"save_strategic_informator failed: {e}")
        return {"error": str(e)}


async def register_agent_spec() -> None:
    """Register Marketing Executive placeholder spec with SK (best-effort)."""
    if not _configured():
        return
    spec = {
        "agent": config.AGENT_NAME,
        "display_name": "Marketing Executive (PLACEHOLDER)",
        "status": "placeholder",
        "model_chat": config.MARKETING_MODEL,
        "capabilities": [
            "slack_dictation_capture",
            "sk_auto_save_for_marketing_scope",
            "strategic_context_recall",
        ],
        "reads_categories": STRATEGIC_CATEGORIES,
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            await client.post(
                f"{_base()}/api/agents/register",
                json=spec, headers=_auth(),
            )
    except Exception as e:
        logger.debug(f"register_agent_spec non-fatal: {e}")
