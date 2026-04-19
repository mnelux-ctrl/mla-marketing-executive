"""config.py — Marketing Executive (PLACEHOLDER).

This service is intentionally minimal. It is a Slack-facing holder
for Stefan's marketing dictations, which it persists to SuperKnowledge
while the full marketing sub-agent design sprint is deferred.
"""

from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    val = os.getenv(name)
    if not val:
        raise RuntimeError(f"Missing required env var: {name}")
    return val


def _optional(name: str, default: str = "") -> str:
    return os.getenv(name, default)


# ── AI ─────────────────────────────────────────────────────────────────────
# Stefan budget rule 2026-04-19: GPT-5.4 default. ANTHROPIC_API_KEY retained
# only as fallback; placeholder paraphrase now runs on GPT-5.4.
OPENAI_API_KEY: str = _optional("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY: str = _optional("ANTHROPIC_API_KEY", "")
MARKETING_MODEL: str = _optional("MARKETING_MODEL", "gpt-5.4")

# ── API Security ───────────────────────────────────────────────────────────
MARKETING_API_KEY: str = _require("MARKETING_API_KEY")

# ── Infra ──────────────────────────────────────────────────────────────────
REDIS_URL: str = _require("REDIS_URL")
PORT: int = int(_optional("PORT", "8010"))

# ── SuperKnowledge ─────────────────────────────────────────────────────────
SUPERKNOWLEDGE_URL: str = _optional("SUPERKNOWLEDGE_URL", "")
SUPERKNOWLEDGE_API_KEY: str = _optional("SUPERKNOWLEDGE_API_KEY", "")

# Marketing Executive acts as the scope for Stefan's marketing dictations.
AGENT_NAME: str = "marketing_executive"

# Default scope for dictations: shared with the marketing branch + Heir +
# Team Manager awareness (the sub-agents don't exist yet, so "all" is fine
# once they're built; for now the actual reads happen from this agent).
DEFAULT_APPLIES_TO: list[str] = [
    "marketing_executive",
    "heir",
    "team_manager",
]

# ── Slack ──────────────────────────────────────────────────────────────────
SLACK_MARKETING_BOT_TOKEN: str = _optional("SLACK_MARKETING_BOT_TOKEN", "")
SLACK_MARKETING_SIGNING_SECRET: str = _optional("SLACK_MARKETING_SIGNING_SECRET", "")
SLACK_STEFAN_USER_ID: str = _optional("SLACK_STEFAN_USER_ID", "")

TIMEZONE: str = _optional("TIMEZONE", "Europe/Podgorica")

# ── Organization ───────────────────────────────────────────────────────────
ORGANIZATION: str = "Montenegro Luxury Association"


def validate_all() -> None:
    """Runtime validation; called in lifespan."""
    # GPT-5.4 default; accept either OPENAI or ANTHROPIC key so old env stays compatible
    assert OPENAI_API_KEY or ANTHROPIC_API_KEY, "need OPENAI_API_KEY (preferred) or ANTHROPIC_API_KEY"
    assert MARKETING_API_KEY
    assert REDIS_URL
