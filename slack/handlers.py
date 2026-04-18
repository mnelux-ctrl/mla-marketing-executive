"""slack/handlers.py — Marketing Executive Slack message handlers.

PLACEHOLDER scope:
  message.im   → text DM from Stefan → brain.exec.handle_message()

This placeholder does NOT process voice / file uploads. Stefan's full
voice-note flow ships with the Marketing sub-agent design sprint.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from slack_bolt.async_app import AsyncApp

from brain.exec import handle_message
from state import redis_client

logger = logging.getLogger(__name__)

DEDUP_TTL = 3600  # 1h


def register_handlers(app: AsyncApp) -> None:
    @app.event("message")
    async def on_message(body: dict, event: dict, client, ack):
        await ack()
        if event.get("bot_id") or event.get("subtype") in {
            "bot_message",
            "message_changed",
            "message_deleted",
        }:
            return

        channel = event.get("channel")
        ts = event.get("ts")
        text = (event.get("text") or "").strip()
        if not channel or not ts or not text:
            return

        if not await _claim_event(ts):
            return

        try:
            reply = await handle_message(channel_id=channel, user_message=text)
        except Exception as e:
            logger.exception("handle_message failed")
            reply = f"(Marketing Executive error: {type(e).__name__}: {e})"

        await _post(client, channel, reply)

    @app.event("file_shared")
    async def on_file_shared(body: dict, event: dict, client, ack):
        """Placeholder — file upload handling is deferred to the post-
        design-sprint build. Politely acknowledge and ignore."""
        await ack()
        channel = event.get("channel_id") or event.get("channel")
        if not channel:
            return
        await _post(
            client,
            channel,
            (
                "📎 Primijećujem da si poslao fajl, ali za sada sam "
                "placeholder i ne obradjujem priloge. Kada se marketing "
                "tim izgradi nakon design sesije, fajlovi će ići u content "
                "calendar. Za sada — slobodno piši tekstualno, sve čuvam u SK."
            ),
        )


# ── Utilities ─────────────────────────────────────────────────────────

async def _claim_event(event_id: str) -> bool:
    """Best-effort dedup via Redis SETNX. Returns True if first seen."""
    try:
        r = redis_client._get_redis()
        key = f"{redis_client.KEY_PREFIX}dedup:{event_id}"
        ok = await r.set(key, "1", ex=DEDUP_TTL, nx=True)
        return bool(ok)
    except Exception as e:
        logger.warning(f"dedup claim failed (allowing event): {e}")
        return True


async def _post(client: Any, channel: str, text: str) -> None:
    chunks = _chunk(text, 3800)
    for idx, c in enumerate(chunks):
        try:
            await client.chat_postMessage(channel=channel, text=c)
            if idx < len(chunks) - 1:
                await asyncio.sleep(0.3)
        except Exception as e:
            logger.warning(f"chat_postMessage failed: {e}")
            break


def _chunk(text: str, size: int) -> list[str]:
    if len(text) <= size:
        return [text]
    out: list[str] = []
    lines = text.split("\n")
    buf: list[str] = []
    cur = 0
    for line in lines:
        add = len(line) + 1
        if cur + add > size and buf:
            out.append("\n".join(buf))
            buf, cur = [line], len(line)
        else:
            buf.append(line)
            cur += add
    if buf:
        out.append("\n".join(buf))
    return out
