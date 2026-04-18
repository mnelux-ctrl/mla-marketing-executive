"""main.py — Marketing Executive (PLACEHOLDER) FastAPI service.

Lifespan:
  1. Validate env
  2. Ping Redis
  3. Pull strategic context from SK (log counts)
  4. Register agent spec with SK (best-effort)
  5. Mount Slack Bolt app if SLACK_MARKETING_BOT_TOKEN present

Status: intentionally minimal until the Marketing design sprint ships.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

import config
from state import redis_client

# Configure logging before anything else
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("marketing.main")


# ── Lifespan ──────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Marketing Executive (PLACEHOLDER) starting up…")

    try:
        config.validate_all()
    except AssertionError as e:
        logger.error(f"Env validation failed: {e}")

    # Redis
    redis_ok = await redis_client.ping()
    logger.info(f"Redis ping: {'ok' if redis_ok else 'FAILED'}")

    # SK context (brand_identity, org_vision, etc.)
    try:
        from superknowledge import client as sk
        ctx = await sk.load_strategic_context()
        count = ctx.count("[") if ctx else 0
        app.state.strategic_context = ctx
        logger.info(f"Loaded SK strategic context: {count} informators")
        try:
            await sk.register_agent_spec()
        except Exception as e:
            logger.debug(f"register_agent_spec non-fatal: {e}")
    except Exception as e:
        app.state.strategic_context = ""
        logger.warning(f"SK startup skipped: {e}")

    # Slack Bolt (optional)
    _mount_slack(app)

    logger.info("Marketing Executive placeholder ready")
    yield

    logger.info("Marketing Executive shutting down…")


def _mount_slack(app: FastAPI) -> None:
    try:
        from slack.bot import get_slack_app
        slack_app = get_slack_app()
        if slack_app is None:
            logger.info("Marketing Slack mount skipped — not configured")
            return

        from slack_bolt.adapter.fastapi.async_handler import AsyncSlackRequestHandler
        handler = AsyncSlackRequestHandler(slack_app)

        @app.post("/slack/marketing/events")
        async def _slack_events(req: Request):
            return await handler.handle(req)

        @app.post("/slack/marketing/interactions")
        async def _slack_interactions(req: Request):
            return await handler.handle(req)

        logger.info(
            "Marketing Slack mounted at /slack/marketing/events + /interactions"
        )
    except Exception as e:
        logger.warning(f"Marketing Slack mount failed: {e}")


app = FastAPI(title="Marketing Executive (PLACEHOLDER)", lifespan=lifespan)


# ── Auth dependency ──────────────────────────────────────────────────

async def require_marketing_key(request: Request) -> None:
    header = request.headers.get("authorization") or ""
    if not header.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="missing bearer token")
    token = header.split(" ", 1)[1].strip()
    if token != config.MARKETING_API_KEY:
        raise HTTPException(status_code=401, detail="bad token")


# ── Routes ───────────────────────────────────────────────────────────

@app.get("/health")
async def health() -> dict:
    redis_ok = await redis_client.ping()
    slack_status = _slack_status()
    sk_configured = bool(config.SUPERKNOWLEDGE_URL and config.SUPERKNOWLEDGE_API_KEY)
    return {
        "service": "marketing-executive",
        "agent": config.AGENT_NAME,
        "status": "placeholder",
        "mode": "intentionally_minimal",
        "design_sprint_pending": True,
        "redis": "ok" if redis_ok else "down",
        "slack_bot": slack_status,
        "superknowledge": "configured" if sk_configured else "missing",
        "timezone": config.TIMEZONE,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def _slack_status() -> str:
    if not (config.SLACK_MARKETING_BOT_TOKEN and config.SLACK_MARKETING_SIGNING_SECRET):
        return "disabled"
    try:
        from slack.bot import get_slack_app
        return "connected" if get_slack_app() is not None else "disabled"
    except Exception:
        return "error"


@app.post("/api/marketing/echo", dependencies=[Depends(require_marketing_key)])
async def api_echo(payload: dict) -> dict:
    """Placeholder handler — stores a message in SK + returns the
    acknowledgement Marketing Executive would have sent over Slack.

    Used for automated smoke tests and for any future agent that wants
    to forward a Stefan dictation via HTTP instead of Slack.
    """
    if not payload or "text" not in payload:
        raise HTTPException(status_code=400, detail="text required")

    from brain.exec import handle_message
    reply = await handle_message(
        channel_id=payload.get("channel_id", "api"),
        user_message=payload["text"],
        applies_to=payload.get("applies_to"),
    )
    return {"reply": reply}


@app.post("/api/marketing/save-note", dependencies=[Depends(require_marketing_key)])
async def api_save_note(payload: dict) -> dict:
    """Save a strategic marketing informator to SK (for Stage 5 loopback)."""
    from superknowledge import client as sk
    if not payload or not all(k in payload for k in ("topic", "content", "category")):
        raise HTTPException(status_code=400, detail="topic, content, category required")
    return await sk.save_strategic_informator(
        topic=payload["topic"],
        content=payload["content"],
        category=payload["category"],
        applies_to=payload.get("applies_to"),
    )


@app.get("/api/marketing/recent-dictations", dependencies=[Depends(require_marketing_key)])
async def api_recent_dictations(n: int = 20) -> dict:
    items = await redis_client.get_recent_dictations(n=n)
    return {"count": len(items), "dictations": items}


# ── Error handler to keep logs tidy ──────────────────────────────────

@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception")
    return JSONResponse(
        status_code=500,
        content={"error": f"{type(exc).__name__}: {exc}"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=config.PORT, reload=False)
