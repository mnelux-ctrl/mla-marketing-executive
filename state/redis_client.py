"""state/redis_client.py — Redis client for Marketing Executive.

Prefix: "marketing:"
Uses:
  - Slack conversation history (TTL 4h)
  - Event dedup (TTL 1h)
  - Dictation log (list, capped at 100)
"""

from __future__ import annotations

import json
import logging
from typing import Optional

import redis.asyncio as aioredis

import config

logger = logging.getLogger(__name__)

KEY_PREFIX = "marketing:"
CONVERSATION_TTL = 4 * 3600       # 4 hours
DICTATIONS_CAP = 100              # keep last 100 Stefan dictations

_redis: Optional[aioredis.Redis] = None


def _get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            config.REDIS_URL, decode_responses=True, encoding="utf-8"
        )
    return _redis


async def ping() -> bool:
    try:
        r = _get_redis()
        return bool(await r.ping())
    except Exception as e:
        logger.error(f"Redis ping failed: {e}")
        return False


# ── Conversation history (Slack DM) ──────────────────────────────────────

async def get_conversation(channel_id: str) -> list[dict]:
    r = _get_redis()
    key = f"{KEY_PREFIX}conv:{channel_id}"
    raw = await r.get(key)
    if not raw:
        return []
    try:
        data = json.loads(raw)
        return data if isinstance(data, list) else []
    except Exception:
        return []


async def save_conversation(channel_id: str, history: list[dict]) -> None:
    r = _get_redis()
    # Trim to last 30 turns — placeholder chatter, not strategic reasoning
    if len(history) > 30:
        history = history[-30:]
    key = f"{KEY_PREFIX}conv:{channel_id}"
    await r.set(key, json.dumps(history, ensure_ascii=False), ex=CONVERSATION_TTL)


async def clear_conversation(channel_id: str) -> None:
    r = _get_redis()
    await r.delete(f"{KEY_PREFIX}conv:{channel_id}")


# ── Dictation log (what Stefan said + where it went in SK) ───────────────

async def log_dictation(item: dict) -> None:
    r = _get_redis()
    key = f"{KEY_PREFIX}dictations"
    await r.lpush(key, json.dumps(item, ensure_ascii=False, default=str))
    await r.ltrim(key, 0, DICTATIONS_CAP - 1)


async def get_recent_dictations(n: int = 20) -> list[dict]:
    r = _get_redis()
    key = f"{KEY_PREFIX}dictations"
    raws = await r.lrange(key, 0, n - 1)
    out: list[dict] = []
    for raw in raws:
        try:
            out.append(json.loads(raw))
        except Exception:
            pass
    return out
