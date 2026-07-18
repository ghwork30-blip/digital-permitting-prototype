from __future__ import annotations

import re
from collections import Counter
from typing import Any


ENTITY_RE = re.compile(
    r"#(?P<id>\d+)\s*=\s*(?P<entity>IFC[A-Z0-9_]+)\((?P<body>.*)\)\s*;",
    re.IGNORECASE,
)
QUOTED_RE = re.compile(r"'((?:''|[^'])*)'")


def _quoted_values(body: str) -> list[str]:
    return [value.replace("''", "'") for value in QUOTED_RE.findall(body)]


def summarise_ifc_text(text: str) -> dict[str, Any]:
    """Extract a lightweight, non-authoritative summary from IFC STEP text.

    This is deliberately not a full IFC parser. It demonstrates an adapter
    boundary and produces information suitable for review before mapping.
    """
    entities = []
    for line in text.splitlines():
        match = ENTITY_RE.search(line.strip())
        if not match:
            continue
        entity = match.group("entity").upper()
        values = _quoted_values(match.group("body"))
        entities.append({
            "step_id": int(match.group("id")),
            "entity": entity,
            "quoted_values": values,
        })

    counts = Counter(item["entity"] for item in entities)
    project_names = [
        item["quoted_values"][1]
        for item in entities
        if item["entity"] == "IFCPROJECT" and len(item["quoted_values"]) > 1
    ]
    building_names = [
        item["quoted_values"][1]
        for item in entities
        if item["entity"] == "IFCBUILDING" and len(item["quoted_values"]) > 1
    ]
    storey_names = [
        item["quoted_values"][1]
        for item in entities
        if item["entity"] == "IFCBUILDINGSTOREY" and len(item["quoted_values"]) > 1
    ]

    return {
        "adapter": "lightweight-ifc-step-summary",
        "full_ifc_parser": False,
        "entity_count": len(entities),
        "entity_counts": dict(sorted(counts.items())),
        "project_names": project_names,
        "building_names": building_names,
        "storey_names": storey_names,
        "storey_count": counts.get("IFCBUILDINGSTOREY", 0),
        "space_count": counts.get("IFCSPACE", 0),
        "warnings": [
            "This adapter does not calculate geometry or legal compliance.",
            "Review extracted values before mapping them into a permit submission.",
        ],
    }


def suggest_submission_patch(summary: dict[str, Any]) -> dict[str, Any]:
    patch: dict[str, Any] = {}
    if summary.get("project_names"):
        patch["submission_title"] = summary["project_names"][0]
    if summary.get("storey_count"):
        patch.setdefault("building", {})["storeys"] = summary["storey_count"]
    if summary.get("building_names"):
        patch.setdefault("metadata", {})["ifc_building_name"] = (
            summary["building_names"][0]
        )
    patch.setdefault("metadata", {})["ifc_adapter"] = summary["adapter"]
    return patch
