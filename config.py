"""config.py — Marketing Studio (10-agent production).

Formerly PLACEHOLDER. Upgraded 2026-04-19 to host the full 10-agent
Marketing team: Director, Research Strategist, Analyst, Video, Photo,
Long-form Writer, Social Writer, Social Manager, Community, Website.

All env vars centralised. Required vars are validated at lifespan;
optional integrations (Buffer, Meta, LinkedIn, TikTok, YouTube, WP, GA4)
degrade gracefully to stubbed clients until Stefan provides creds.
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


def _optional_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


def _optional_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "on"}


# ══════════════════════════════════════════════════════════════════════
# AI model selection (Stefan GPT-5.4 budget rule, Opus override via env)
# ══════════════════════════════════════════════════════════════════════

# Default: GPT-5.4 for every agent (budget rule). Stefan can override per
# agent via env if he wants Opus for Analyst/Long-form per his brief.
OPENAI_API_KEY: str = _optional("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY: str = _optional("ANTHROPIC_API_KEY", "")

_DEFAULT_MODEL = _optional("MARKETING_MODEL", "gpt-5.4")

# Per-agent model overrides. Leave empty to use the default (recommended).
MODEL_DIRECTOR: str = _optional("MARKETING_DIRECTOR_MODEL", _DEFAULT_MODEL)
MODEL_RESEARCH: str = _optional("MARKETING_RESEARCH_MODEL", _DEFAULT_MODEL)
MODEL_ANALYST: str = _optional("MARKETING_ANALYST_MODEL", _DEFAULT_MODEL)
MODEL_VIDEO: str = _optional("MARKETING_VIDEO_MODEL", _DEFAULT_MODEL)
MODEL_PHOTO: str = _optional("MARKETING_PHOTO_MODEL", _DEFAULT_MODEL)
MODEL_LONGFORM: str = _optional("MARKETING_LONGFORM_MODEL", _DEFAULT_MODEL)
MODEL_SOCIAL_WRITER: str = _optional("MARKETING_SOCIAL_WRITER_MODEL", _DEFAULT_MODEL)
MODEL_SOCIAL_MANAGER: str = _optional("MARKETING_SOCIAL_MANAGER_MODEL", _DEFAULT_MODEL)
MODEL_COMMUNITY: str = _optional("MARKETING_COMMUNITY_MODEL", _DEFAULT_MODEL)
MODEL_WEBSITE: str = _optional("MARKETING_WEBSITE_MODEL", _DEFAULT_MODEL)

# Fallback for tools that only accept a single "model" value.
MARKETING_MODEL: str = _DEFAULT_MODEL


# ══════════════════════════════════════════════════════════════════════
# API Security (inbound HTTP API — COO delegation + Stefan reports)
# ══════════════════════════════════════════════════════════════════════

MARKETING_API_KEY: str = _require("MARKETING_API_KEY")


# ══════════════════════════════════════════════════════════════════════
# Infrastructure
# ══════════════════════════════════════════════════════════════════════

REDIS_URL: str = _require("REDIS_URL")
PORT: int = _optional_int("PORT", 8010)
TIMEZONE: str = _optional("TIMEZONE", "Europe/Podgorica")
ENV: str = _optional("ENV", "production")


# ══════════════════════════════════════════════════════════════════════
# SuperKnowledge
# ══════════════════════════════════════════════════════════════════════

SUPERKNOWLEDGE_URL: str = _optional("SUPERKNOWLEDGE_URL", "")
SUPERKNOWLEDGE_API_KEY: str = _optional("SUPERKNOWLEDGE_API_KEY", "")


# ══════════════════════════════════════════════════════════════════════
# Team Manager relay (for specialist → Stefan notifications)
# ══════════════════════════════════════════════════════════════════════

TEAM_MANAGER_URL: str = _optional(
    "TEAM_MANAGER_URL",
    "https://mla-team-manager-production.up.railway.app",
)
TEAM_MANAGER_API_KEY: str = _optional("TEAM_MANAGER_API_KEY", "")


# ══════════════════════════════════════════════════════════════════════
# Slack (Marketing Executive bot)
# ══════════════════════════════════════════════════════════════════════

SLACK_MARKETING_BOT_TOKEN: str = _optional("SLACK_MARKETING_BOT_TOKEN", "")
SLACK_MARKETING_SIGNING_SECRET: str = _optional("SLACK_MARKETING_SIGNING_SECRET", "")
SLACK_STEFAN_USER_ID: str = _optional("SLACK_STEFAN_USER_ID", "")


# ══════════════════════════════════════════════════════════════════════
# Agent identity
# ══════════════════════════════════════════════════════════════════════

AGENT_NAME: str = "marketing_executive"
AGENT_DISPLAY_NAME: str = "Marketing Studio"
ORGANIZATION: str = "Montenegro Luxury Association"
BOSS_NAME: str = _optional("BOSS_NAME", "Stefan")
BOSS_FULL_NAME: str = _optional("BOSS_FULL_NAME", "Stefan Stešević")

# Default scope for dictations (back-compat with placeholder).
DEFAULT_APPLIES_TO: list[str] = [
    "marketing_executive",
    "heir",
    "team_manager",
]


# ══════════════════════════════════════════════════════════════════════
# External services — functional (already in MLA ecosystem)
# ══════════════════════════════════════════════════════════════════════

# fal.ai — image + video generation
FAL_KEY: str = _optional("FAL_KEY", "")

# Shotstack — video editing + render
SHOTSTACK_API_KEY: str = _optional("SHOTSTACK_API_KEY", "")
SHOTSTACK_OWNER_ID: str = _optional("SHOTSTACK_OWNER_ID", "")
SHOTSTACK_ENV: str = _optional("SHOTSTACK_ENV", "stage")  # "stage" or "v1"

# Tavily — web search for Research Strategist
TAVILY_API_KEY: str = _optional("TAVILY_API_KEY", "")


# ══════════════════════════════════════════════════════════════════════
# External services — STUBS (Stefan provides creds tomorrow)
# ══════════════════════════════════════════════════════════════════════

# Buffer (social scheduling)
BUFFER_ACCESS_TOKEN: str = _optional("BUFFER_ACCESS_TOKEN", "")
# Profile IDs per platform (Buffer assigns one per connected account)
BUFFER_PROFILE_INSTAGRAM: str = _optional("BUFFER_PROFILE_INSTAGRAM", "")
BUFFER_PROFILE_LINKEDIN: str = _optional("BUFFER_PROFILE_LINKEDIN", "")
BUFFER_PROFILE_TIKTOK: str = _optional("BUFFER_PROFILE_TIKTOK", "")
BUFFER_PROFILE_YOUTUBE: str = _optional("BUFFER_PROFILE_YOUTUBE", "")
BUFFER_PROFILE_FACEBOOK: str = _optional("BUFFER_PROFILE_FACEBOOK", "")

# Meta Graph (Instagram + Facebook direct — complement to Buffer for analytics/comments)
META_ACCESS_TOKEN: str = _optional("META_ACCESS_TOKEN", "")
META_IG_BUSINESS_ID: str = _optional("META_IG_BUSINESS_ID", "")
META_FB_PAGE_ID: str = _optional("META_FB_PAGE_ID", "")
META_APP_SECRET: str = _optional("META_APP_SECRET", "")

# LinkedIn (direct — company page analytics + posts)
LINKEDIN_ACCESS_TOKEN: str = _optional("LINKEDIN_ACCESS_TOKEN", "")
LINKEDIN_ORG_URN: str = _optional("LINKEDIN_ORG_URN", "")  # e.g. urn:li:organization:12345

# TikTok Business API
TIKTOK_ACCESS_TOKEN: str = _optional("TIKTOK_ACCESS_TOKEN", "")
TIKTOK_BUSINESS_ID: str = _optional("TIKTOK_BUSINESS_ID", "")

# YouTube Data API v3
YOUTUBE_API_KEY: str = _optional("YOUTUBE_API_KEY", "")
YOUTUBE_CHANNEL_ID: str = _optional("YOUTUBE_CHANNEL_ID", "")
# YouTube uploads need OAuth; stored as encoded JSON
YOUTUBE_OAUTH_JSON: str = _optional("YOUTUBE_OAUTH_JSON", "")

# Website (mnelux.com — currently hand-developed; WP support available
# once Stefan decides on final stack)
WEBSITE_KIND: str = _optional("WEBSITE_KIND", "custom")  # "custom" | "wordpress" | "webflow" | "ghost"
WP_URL: str = _optional("WP_URL", "https://mnelux.com")
WP_USERNAME: str = _optional("WP_USERNAME", "")
WP_APPLICATION_PASSWORD: str = _optional("WP_APPLICATION_PASSWORD", "")
# Generic website publish webhook (for custom stacks)
WEBSITE_PUBLISH_WEBHOOK: str = _optional("WEBSITE_PUBLISH_WEBHOOK", "")
WEBSITE_PUBLISH_SECRET: str = _optional("WEBSITE_PUBLISH_SECRET", "")

# Google Analytics 4
GA4_CREDENTIALS_JSON: str = _optional("GA4_CREDENTIALS_JSON", "")
GA4_PROPERTY_ID: str = _optional("GA4_PROPERTY_ID", "")


# ══════════════════════════════════════════════════════════════════════
# Scheduler
# ══════════════════════════════════════════════════════════════════════

SCHEDULER_ENABLED: bool = _optional_bool("MARKETING_SCHEDULER_ENABLED", True)
ANALYST_WEEKLY_REPORT_DAY: str = _optional("ANALYST_WEEKLY_REPORT_DAY", "mon")
ANALYST_WEEKLY_REPORT_HOUR: int = _optional_int("ANALYST_WEEKLY_REPORT_HOUR", 9)
COMMUNITY_SWEEP_HOUR_MORNING: int = _optional_int("COMMUNITY_SWEEP_HOUR_MORNING", 9)
COMMUNITY_SWEEP_HOUR_EVENING: int = _optional_int("COMMUNITY_SWEEP_HOUR_EVENING", 18)
RESEARCH_WEEKLY_HOOKS_DAY: str = _optional("RESEARCH_WEEKLY_HOOKS_DAY", "sun")
RESEARCH_WEEKLY_HOOKS_HOUR: int = _optional_int("RESEARCH_WEEKLY_HOOKS_HOUR", 18)


# ══════════════════════════════════════════════════════════════════════
# Brand + platform defaults
# ══════════════════════════════════════════════════════════════════════

BRAND_LOGO_URL: str = _optional(
    "BRAND_LOGO_URL",
    "",  # Stefan to provide — Cloudinary/Drive-hosted MLA logo
)
BRAND_LOGO_POSITION_DEFAULT: str = _optional("BRAND_LOGO_POSITION_DEFAULT", "bottom-right")
BRAND_LOGO_OPACITY_DEFAULT: float = float(_optional("BRAND_LOGO_OPACITY_DEFAULT", "0.85"))
BRAND_LOGO_SCALE_DEFAULT: float = float(_optional("BRAND_LOGO_SCALE_DEFAULT", "0.11"))

# Where archived content lives locally (and via mounted Railway volume).
CONTENT_ARCHIVE_DIR: str = _optional("CONTENT_ARCHIVE_DIR", "/tmp/mla-marketing-archive")


# ══════════════════════════════════════════════════════════════════════
# Validation
# ══════════════════════════════════════════════════════════════════════

def validate_all() -> None:
    """Runtime validation. Required vars hard-fail; everything else is
    optional and the relevant agent/tool will report a clearer error."""
    assert OPENAI_API_KEY or ANTHROPIC_API_KEY, (
        "Need OPENAI_API_KEY (preferred — GPT-5.4) or ANTHROPIC_API_KEY"
    )
    assert MARKETING_API_KEY, "MARKETING_API_KEY required"
    assert REDIS_URL, "REDIS_URL required"


# ══════════════════════════════════════════════════════════════════════
# Introspection helpers (used by /health + DEPLOY.md smoke)
# ══════════════════════════════════════════════════════════════════════

def integration_status() -> dict[str, str]:
    """Return a dict of {integration: 'configured' | 'stub'} for /health."""
    return {
        "openai": "configured" if OPENAI_API_KEY else "missing",
        "anthropic": "configured" if ANTHROPIC_API_KEY else "missing",
        "redis": "configured" if REDIS_URL else "missing",
        "superknowledge": "configured" if SUPERKNOWLEDGE_URL and SUPERKNOWLEDGE_API_KEY else "stub",
        "team_manager": "configured" if TEAM_MANAGER_API_KEY else "stub",
        "slack": "configured" if SLACK_MARKETING_BOT_TOKEN and SLACK_MARKETING_SIGNING_SECRET else "stub",
        "fal": "configured" if FAL_KEY else "stub",
        "shotstack": "configured" if SHOTSTACK_API_KEY else "stub",
        "tavily": "configured" if TAVILY_API_KEY else "stub",
        "buffer": "configured" if BUFFER_ACCESS_TOKEN else "stub",
        "meta": "configured" if META_ACCESS_TOKEN else "stub",
        "linkedin": "configured" if LINKEDIN_ACCESS_TOKEN else "stub",
        "tiktok": "configured" if TIKTOK_ACCESS_TOKEN else "stub",
        "youtube": "configured" if YOUTUBE_API_KEY else "stub",
        "wordpress": "configured" if WP_USERNAME and WP_APPLICATION_PASSWORD else "stub",
        "ga4": "configured" if GA4_PROPERTY_ID else "stub",
    }
