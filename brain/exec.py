"""brain/exec.py — Marketing Executive (PLACEHOLDER) brain.

INTENTIONALLY MINIMAL. This agent does not yet reason or produce
marketing artifacts. It does exactly three things when Stefan DMs:

  1. Save the inbound message to SuperKnowledge with
     applies_to=["marketing_executive", ...] so the future sub-agents
     inherit the full dictation history when the design sprint ships.
  2. Return a standard acknowledgement in Serbian letting Stefan know
     the Marketing branch is deferred to a design sprint.
  3. Log the dictation to Redis for quick read-back via API.

The one piece of AI this placeholder uses is a tiny Sonnet call to
paraphrase the acknowledgement with brand-aligned tone (pulled from SK
strategic context). Keeps the placeholder from sounding like a template.
The call is best-effort — on any failure we return the baked fallback.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

import httpx
import pytz

import config
from state import redis_client
from superknowledge import client as sk

logger = logging.getLogger(__name__)


PERSONA = """You are the **Marketing Executive** for Montenegro Luxury
Association (MLA), reporting to COO Nikolina.

Your current status: **PLACEHOLDER**. The full marketing team (Trends
Researcher, SEO, Email, Content, Social, Community) is intentionally
deferred to a dedicated design sprint with Stefan, because the marketing
branch is one of the most strategic and must be designed properly
before any build.

While you are a placeholder, your ONLY job is:
  1. Thank Stefan warmly for each marketing-related message he sends.
  2. Explicitly remind him (once, concisely) that you are preparing
     for the design sprint and cannot yet execute marketing work.
  3. Confirm that you HAVE saved his input to SuperKnowledge so the
     future sub-agents inherit his guidance.

Tone: brand-aligned (luxury, warm, grounded in Montenegro), concise,
in Serbian by default (Stefan's primary language), switch to English
if Stefan writes in English. Never promise work you can't deliver.
Never claim to have generated content, published anything, or contacted
external parties. You are strictly a listening + recording placeholder.
"""


BAKED_ACKNOWLEDGEMENT_SR = (
    "Hvala, Stefane. Još nisam gotov — pripremam se za design sesiju "
    "sa tobom o marketing branchu. Sve što mi kažeš čuvam u "
    "SuperKnowledge (kao `brand_identity` ili `stefan_strategic_context` "
    "informator, u zavisnosti od sadržaja), da kad sub-agenti budu "
    "izgrađeni naslijede cijeli tvoj kontekst."
)

BAKED_ACKNOWLEDGEMENT_EN = (
    "Thanks, Stefan. I'm not ready yet — I'm preparing for the design "
    "sprint with you on the marketing branch. Everything you tell me I "
    "save to SuperKnowledge (as `brand_identity` or "
    "`stefan_strategic_context` informator, depending on content) so "
    "the sub-agents inherit your full guidance once they're built."
)


def _now_podgorica() -> str:
    tz = pytz.timezone(config.TIMEZONE)
    return datetime.now(tz).strftime("%Y-%m-%d %H:%M %Z")


def _looks_english(text: str) -> bool:
    """Very rough heuristic: if the message contains common English
    function words and no Serbian diacritics, treat as English."""
    lower = text.lower()
    if any(ch in text for ch in "čćđšžČĆĐŠŽ"):
        return False
    english_markers = (" the ", " and ", " you ", " please ", " thanks ", " hello ")
    return any(m in f" {lower} " for m in english_markers)


async def _gpt_paraphrase(system: str, user: str, max_tokens: int = 300) -> str:
    """GPT-5.4 chat completion for the ack paraphrase (Stefan budget rule)."""
    api_key = config.OPENAI_API_KEY
    if not api_key:
        return ""
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": config.MARKETING_MODEL,
                    "max_completion_tokens": max_tokens,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                },
            )
            if r.status_code != 200:
                logger.warning(f"marketing gpt non-200: {r.status_code}")
                return ""
            data = r.json()
            choices = data.get("choices", [])
            if not choices:
                return ""
            return (choices[0].get("message") or {}).get("content", "").strip()
    except Exception as e:
        logger.warning(f"marketing gpt call failed: {e}")
        return ""


def build_system_prompt(sk_context: str = "") -> str:
    parts = [PERSONA, f"NOW: {_now_podgorica()}"]
    if sk_context:
        parts.append(sk_context)
    parts.append(
        "HOW YOU RESPOND:\n"
        "- Maximum 3 short sentences.\n"
        "- Never invent marketing deliverables.\n"
        "- Confirm the SK save explicitly so Stefan trusts the pipeline.\n"
        "- If Stefan tags a strategic category (e.g. 'ovo je "
        "brand_identity'), acknowledge the scope.\n"
    )
    return "\n\n".join(parts)


async def handle_message(
    channel_id: str,
    user_message: str,
    applies_to: Optional[list[str]] = None,
) -> str:
    """Single-turn placeholder handler.

    1) Save message to SK (best-effort)
    2) Log dictation to Redis
    3) Return acknowledgement (AI-tuned if possible, else baked fallback)
    """
    # 1) SK save
    sk_save_result = await sk.save_dictation(
        content=user_message,
        topic="slack_dictation",
        applies_to=applies_to,
    )
    sk_saved = not bool(sk_save_result.get("error"))

    # 2) Redis dictation log
    try:
        await redis_client.log_dictation({
            "channel_id": channel_id,
            "text": user_message[:2000],
            "sk_saved": sk_saved,
            "sk_result": {
                k: v for k, v in sk_save_result.items()
                if k in ("id", "knowledge_id", "saved", "skipped", "error")
            },
            "ts": _now_podgorica(),
        })
    except Exception as e:
        logger.warning(f"log_dictation failed: {e}")

    # 3) Tone-align the ack with Sonnet; fall back to baked string
    fallback = (
        BAKED_ACKNOWLEDGEMENT_EN
        if _looks_english(user_message)
        else BAKED_ACKNOWLEDGEMENT_SR
    )
    sk_note = (
        "SK zapis: sačuvano."
        if not _looks_english(user_message)
        else "SK record: saved."
    ) if sk_saved else (
        "Napomena: SuperKnowledge nije dostupan sada, ali pamtim lokalno."
        if not _looks_english(user_message)
        else "Note: SuperKnowledge unavailable right now, but I'm keeping "
             "it locally."
    )

    try:
        sk_context = await sk.load_strategic_context()
    except Exception:
        sk_context = ""

    system_prompt = build_system_prompt(sk_context=sk_context)
    user_prompt = (
        f"Stefan just wrote (paste below between triple backticks). "
        f"Reply ONLY with the brief placeholder acknowledgement "
        f"described in the system prompt. Keep to 3 sentences "
        f"max. End with this exact line on its own: {sk_note}\n\n"
        f"```\n{user_message[:2000]}\n```"
    )
    text = await _gpt_paraphrase(system_prompt, user_prompt, max_tokens=300)
    if not text:
        return f"{fallback}\n\n{sk_note}"
    if sk_note not in text:
        text = f"{text}\n\n{sk_note}"
    return text
