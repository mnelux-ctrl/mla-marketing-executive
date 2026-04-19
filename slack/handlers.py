"""slack/handlers.py — Marketing Studio Slack handlers.

On any Stefan DM, we route through `brain.exec.handle_message` which
runs the Director and its 10-agent orchestration. The reply comes back
as text (or a Block Kit approval card when the Director called
`present_to_stefan`).
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from slack_bolt.async_app import AsyncApp

from brain.exec import handle_message
from slack.approval import build_presentation_blocks
from state import redis_client

logger = logging.getLogger(__name__)

DEDUP_TTL = 3600  # 1 h


def register_handlers(app: AsyncApp) -> None:
    @app.event("message")
    async def on_message(body: dict, event: dict, client, ack):
        await ack()
        if event.get("bot_id") or event.get("subtype") in {
            "bot_message", "message_changed", "message_deleted",
        }:
            return

        channel = event.get("channel")
        ts = event.get("ts")
        text = (event.get("text") or "").strip()
        files = event.get("files", []) or []
        if not channel or not ts:
            return
        if not text and not files:
            return

        if not await _claim_event(ts):
            return

        # ── Auto-extract text from non-voice attachments ─────────────────
        # Pull PDFs/DOCX/XLSX/PPTX/image bodies through mla-doc-reader so
        # the Director brain sees the content as conversation context.
        non_voice_files = [
            f for f in files
            if "audio" not in f.get("mimetype", "")
            and f.get("subtype", "") != "slack_audio"
            and f.get("mode") != "voice"
        ]
        if non_voice_files:
            try:
                import config as _cfg
                from shared.doc_reader import read_slack_file
                bot_token = getattr(_cfg, "SLACK_MARKETING_BOT_TOKEN", "") or ""
                doc_blocks: list[str] = []
                for f in non_voice_files:
                    name = f.get("name", "") or f.get("title", "") or "(unnamed file)"
                    try:
                        res = await asyncio.to_thread(
                            read_slack_file, f, bot_token,
                        )
                    except Exception as e:
                        logger.warning(f"doc-reader call failed for {name}: {e}")
                        res = {"ok": False, "error": str(e)}
                    if res.get("ok"):
                        body = (res.get("text") or "").strip()
                        if body:
                            doc_blocks.append(
                                f"--- Attached file: {name} ({res.get('char_count',0)} chars) ---\n{body}"
                            )
                        else:
                            doc_blocks.append(f"--- Attached file: {name} (no text extracted) ---")
                    else:
                        err = res.get("error", "unknown")
                        doc_blocks.append(f"--- Attached file: {name} (doc-reader error: {err[:200]}) ---")
                if doc_blocks:
                    prefix = "\n\n".join(doc_blocks)
                    text = f"{prefix}\n\n{text}".strip() if text else prefix
            except Exception as e:
                logger.warning(f"shared.doc_reader unavailable: {e}")

        if not text:
            return

        try:
            reply = await handle_message(channel_id=channel, user_message=text)
        except Exception as e:
            logger.exception("handle_message failed")
            reply = f"(Marketing Studio error: {type(e).__name__}: {e})"

        # If the Director's reply includes a structured presentation JSON
        # block, render as Block Kit approval card; else plain text.
        blocks = _try_extract_approval_blocks(reply)
        if blocks:
            try:
                await client.chat_postMessage(
                    channel=channel,
                    blocks=blocks,
                    text="Marketing Studio — production ready for your eye",
                )
                return
            except Exception as e:
                logger.warning(f"blocks post failed, falling back to text: {e}")

        await _post_text(client, channel, reply)

    @app.event("file_shared")
    async def on_file_shared(body: dict, event: dict, client, ack):
        await ack()
        # Stefan may share reference images or raw footage. For now we
        # acknowledge and route as a text message with the file URL.
        channel = event.get("channel_id") or event.get("channel")
        file_id = event.get("file_id") or event.get("file", {}).get("id", "")
        if not channel:
            return
        try:
            # Fetch file info
            info = await client.files_info(file=file_id)
            url = info.get("file", {}).get("url_private_download", "")
            name = info.get("file", {}).get("name", "uploaded_file")
            message = (
                f"[file shared by Stefan] {name} — {url}\n\n"
                "Please inventory this file and determine if it should be "
                "used as source footage, reference image, or archive."
            )
            reply = await handle_message(channel_id=channel, user_message=message)
            await _post_text(client, channel, reply)
        except Exception as e:
            logger.warning(f"file_shared handler failed: {e}")
            await _post_text(channel, "File noted — integration pending.", client)


# ── Utilities ─────────────────────────────────────────────────────────

async def _claim_event(event_id: str) -> bool:
    try:
        r = redis_client._get_redis()
        key = f"{redis_client.KEY_PREFIX}dedup:{event_id}"
        ok = await r.set(key, "1", ex=DEDUP_TTL, nx=True)
        return bool(ok)
    except Exception as e:
        logger.warning(f"dedup claim failed (allowing event): {e}")
        return True


def _try_extract_approval_blocks(text: str) -> list[dict] | None:
    """If the Director's reply is a JSON object with {presentation:...},
    render it as Block Kit. Otherwise return None."""
    stripped = text.strip()
    if not (stripped.startswith("{") and stripped.endswith("}")):
        return None
    try:
        data = json.loads(stripped)
        if isinstance(data, dict) and "presentation" in data:
            return build_presentation_blocks(data["presentation"])
    except Exception:
        pass
    return None


async def _post_text(client: Any, channel: str, text: str) -> None:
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
