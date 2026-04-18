"""slack/callbacks.py — Slack interaction callbacks (block actions).

PLACEHOLDER: no interactive buttons yet. Acknowledgers ship to avoid
"this app is not responding" warnings if buttons are added later.
"""

from __future__ import annotations

import logging

from slack_bolt.async_app import AsyncApp

logger = logging.getLogger(__name__)


def register_callbacks(app: AsyncApp) -> None:
    @app.action("marketing_ack")
    async def _ack_placeholder(ack, body):
        await ack()
        logger.debug("marketing_ack action received: %s", body.get("user", {}).get("id"))
