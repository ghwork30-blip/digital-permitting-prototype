from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from time import perf_counter
from typing import Any

from models.permit_models import PermitSubmission
from services.common import Finding, ServiceResult, ServiceStatus


RULE_PACK_DIR = Path(__file__).parent / "rule_packs"
DEFAULT_RULE_PACK_ID = "demo-nl-information-quality-2026"


def _is_missing(value: Any) -> bool:
    return value is None or value == "" or value == []


def _get_path(data: dict, path: str) -> Any:
    current: Any = data
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


@lru_cache(maxsize=16)
def load_rule_pack(rule_pack_id: str = DEFAULT_RULE_PACK_ID) -> dict:
    path = RULE_PACK_DIR / f"{rule_pack_id.replace('-', '_')}.json"
    if not path.exists():
        # Support the shipped filename while keeping human-readable IDs.
        candidates = list(RULE_PACK_DIR.glob("*.json"))
        for candidate in candidates:
            data = json.loads(candidate.read_text(encoding="utf-8"))
            if data.get("id") == rule_pack_id:
                return data
        raise KeyError(f"Unknown rule pack: {rule_pack_id}")
    return json.loads(path.read_text(encoding="utf-8"))


def available_rule_packs() -> list[dict]:
    packs = []
    for path in sorted(RULE_PACK_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        packs.append({
            key: data.get(key)
            for key in [
                "id", "title", "version", "jurisdiction",
                "effective_from", "effective_to", "publisher",
                "source_type", "source_reference", "disclaimer",
            ]
        })
    return packs


def _format(template: str, rule: dict, details: str = "") -> str:
    values = dict(rule)
    values["details"] = details
    return template.format(**values)


def _violated(rule: dict, submission: PermitSubmission) -> tuple[bool, str]:
    data = submission.model_dump(mode="json")
    predicate = rule["predicate"]
    field = rule.get("field", "")
    value = _get_path(data, field) if field else None

    if predicate == "required":
        return _is_missing(value), ""

    if predicate == "numeric_min":
        return value is None or value < rule["threshold"], ""

    if predicate == "list_nonempty":
        return not isinstance(value, list) or len(value) == 0, ""

    if predicate == "average_storey_height_min":
        b = submission.building
        return b.height_m / b.storeys < rule["threshold"], ""

    if predicate == "average_storey_height_max":
        b = submission.building
        return b.height_m / b.storeys > rule["threshold"], ""

    if predicate == "gross_footprint_storey_consistency":
        b = submission.building
        if b.footprint_area_m2 is None:
            return False, ""
        ratio = b.gross_floor_area_m2 / b.footprint_area_m2
        return ratio > b.storeys + rule["allowance"], f"ratio={ratio:.2f}"

    if predicate == "residential_units_positive":
        b = submission.building
        return b.use_type.value == "residential" and b.residential_units <= 0, ""

    if predicate == "gross_area_per_storey_min":
        b = submission.building
        return b.gross_floor_area_m2 / b.storeys < rule["threshold"], ""

    if predicate == "required_if_numeric_gt":
        condition_value = _get_path(data, rule["condition_field"])
        applies = (
            condition_value is not None
            and condition_value > rule["condition_threshold"]
        )
        return applies and _is_missing(value), ""

    if predicate == "residential_large_min_routes":
        b = submission.building
        routes = b.fire_safety.evacuation_routes
        applies = (
            b.use_type.value == "residential"
            and b.residential_units > rule["unit_threshold"]
        )
        return applies and (routes is None or routes < rule["route_threshold"]), ""

    if predicate == "document_type_present":
        target = rule["document_type"].upper()
        present = any(
            document.document_type.upper() == target
            for document in submission.documents
        )
        return not present, ""

    if predicate == "document_keyword_if_service":
        requested = {item.value for item in submission.requested_checks}
        if rule["service"] not in requested:
            return False, ""
        keywords = [item.lower() for item in rule["keywords"]]
        present = any(
            any(
                keyword in f"{document.name} {document.reference}".lower()
                for keyword in keywords
            )
            for document in submission.documents
        )
        return not present, ""

    if predicate == "document_types_supported":
        supported = {item.upper() for item in rule["supported"]}
        unsupported = sorted({
            document.document_type.upper()
            for document in submission.documents
            if document.document_type.upper() not in supported
        })
        return bool(unsupported), ", ".join(unsupported)

    if predicate == "document_attribute_required":
        attribute = rule["attribute"]
        missing = [
            document.name
            for document in submission.documents
            if _is_missing(getattr(document, attribute))
        ]
        return bool(missing), ", ".join(missing)

    raise ValueError(f"Unsupported predicate: {predicate}")


def evaluate_service(
    submission: PermitSubmission,
    service_name: str,
    rule_pack_id: str = DEFAULT_RULE_PACK_ID,
) -> ServiceResult:
    started = perf_counter()
    pack = load_rule_pack(rule_pack_id)
    service = pack["services"][service_name]
    findings: list[Finding] = []

    for rule in service["rules"]:
        violated, details = _violated(rule, submission)
        if not violated:
            continue
        findings.append(
            Finding(
                code=rule["code"],
                title=rule["title"],
                severity=ServiceStatus(rule["severity"]),
                message=_format(rule["message"], rule, details),
                field=rule.get("field", ""),
                recommendation=_format(
                    rule["recommendation"], rule, details
                ),
                rule_type=pack["source_type"],
                rule_pack_id=pack["id"],
                rule_pack_version=pack["version"],
                source_reference=pack["source_reference"],
            )
        )

    severities = {item.severity for item in findings}
    if ServiceStatus.failed in severities:
        status = ServiceStatus.failed
    elif ServiceStatus.warning in severities:
        status = ServiceStatus.warning
    else:
        status = ServiceStatus.passed

    return ServiceResult(
        service=service_name,
        title=service["title"],
        service_version=service["version"],
        rule_pack_id=pack["id"],
        rule_pack_version=pack["version"],
        status=status,
        checks_executed=len(service["rules"]),
        duration_ms=round((perf_counter() - started) * 1000, 3),
        findings=findings,
    )
