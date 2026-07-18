from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Iterable


GENESIS_HASH = "0" * 64


def _hash_event(event: dict) -> str:
    canonical = json.dumps(
        event,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_hash_chain(events: Iterable[dict]) -> list[dict]:
    chain = []
    previous_hash = GENESIS_HASH
    for sequence, event in enumerate(events, start=1):
        payload = {
            "sequence": sequence,
            "timestamp_utc": event.get(
                "timestamp_utc",
                datetime.now(timezone.utc).isoformat(),
            ),
            "stage": event["stage"],
            "status": event["status"],
            "actor": event.get("actor", "federated-permit-platform"),
            "detail": event["detail"],
            "previous_hash": previous_hash,
        }
        payload["event_hash"] = _hash_event(payload)
        chain.append(payload)
        previous_hash = payload["event_hash"]
    return chain


def verify_hash_chain(chain: list[dict]) -> bool:
    previous_hash = GENESIS_HASH
    for event in chain:
        if event.get("previous_hash") != previous_hash:
            return False
        candidate = dict(event)
        claimed_hash = candidate.pop("event_hash", None)
        if claimed_hash != _hash_event(candidate):
            return False
        previous_hash = claimed_hash
    return True
