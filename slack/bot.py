"""slack/bot.py — Slack Bolt app singleton for Marketing Executive.

Enforces stefan_only middleware, registers message handler + (placeholder)
interaction callbacks.
"""

from __future__ import annotations

import logging
from typing import Optional

from slack_bolt.async_app import AsyncApp

import config
from slack.handlers import register_handlers
from slack.callbacks import register_callbacks
from slack.middleware import stefan_only

logger = logging.getLogger(__name__)

_app: Optional[AsyncApp] = None


def get_slack_app() -> Optional[AsyncApp]:
    """Return the Bolt app, or None if Slack isn't configured (graceful)."""
    global _app
    if _app is not None:
        return _app

    token = config.SLACK_MARKETING_BOT_TOKEN
    secret = config.SLACK_MARKETING_SIGNING_SECRET
    if not token or not secret:
        logger.warning(
            "Marketing Slack disabled — SLACK_MARKETING_BOT_TOKEN or "
            "SIGNING_SECRET missing"
        )
        return None

    app = AsyncApp(
        token=token,
        signing_secret=secret,
        raise_error_for_unhandled_request=False,
    )

    # Stefan-only guard
    app.use(stefan_only)

    register_handlers(app)
    register_callbacks(app)

    _app = app
    logger.info("Marketing Executive Slack Bolt app initialised")
    return _app
