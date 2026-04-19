"""integrations/tm_relay.py — Team Manager relay (wrapper around shared/tm_relay).

Phase A (2026-04-19): moved the implementation to `shared/tm_relay.py` so
all 11 MLA agents use byte-identical code. This file keeps its existing
public API (`relay(...)`) so no existing Marketing Studio caller needs
editing.

See shared/tm_relay.py for the full implementation and contract.
"""

from __future__ import annotations

from typing import Optional

from shared.tm_relay import relay as _shared_relay


async def relay(
    kind: str,
    title: str,
    body: str,
    severity: str = "medium",
    audience: str = "stefan",
    source_sub_agent: Optional[str] = None,
) -> dict:
    """Thin wrapper forwarding to shared.tm_relay.relay.

    Keeps the historical Marketing Studio signature so existing callers
    (Director, Analyst, Community agent, Research Strategist, scheduler
    jobs) continue to work without edits.
    """
    return await _shared_relay(
        kind=kind,
        title=title,
        body=body,
        severity=severity,
        audience=audience,
        source_sub_agent=source_sub_agent,
    )
