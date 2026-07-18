from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict

from audit.hash_chain import build_hash_chain, verify_hash_chain
from models.permit_models import PermitSubmission
from rules.rule_engine import DEFAULT_RULE_PACK_ID, load_rule_pack
from services.common import ServiceStatus
from services.registry import SERVICE_REGISTRY


COMPLETENESS_PATHS = [
    "location.parcel_id",
    "location.latitude",
    "location.longitude",
    "building.footprint_area_m2",
    "building.construction_year",
    "building.envelope.wall_u_value_w_m2k",
    "building.envelope.roof_u_value_w_m2k",
    "building.envelope.window_u_value_w_m2k",
    "building.envelope.glazing_ratio_percent",
    "building.energy_systems.heating_system",
    "building.energy_systems.ventilation_system",
    "building.energy_systems.estimated_primary_energy_kwh_m2_year",
    "building.fire_safety.occupancy_class",
    "building.fire_safety.evacuation_routes",
    "building.fire_safety.fire_compartments",
    "building.fire_safety.detection_system",
    "building.fire_safety.sprinkler_system",
    "documents",
]


def _get_path(data: dict, path: str) -> Any:
    current: Any = data
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def calculate_completeness(submission: PermitSubmission) -> tuple[int, list[str]]:
    data = submission.model_dump(mode="json")
    missing = []
    for path in COMPLETENESS_PATHS:
        value = _get_path(data, path)
        if value is None or value == "" or value == []:
            missing.append(path)
    completed = len(COMPLETENESS_PATHS) - len(missing)
    score = round(100 * completed / len(COMPLETENESS_PATHS))
    return score, missing


def _digest_submission(submission: PermitSubmission) -> str:
    canonical = json.dumps(
        submission.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _severity_counts(service_results: list[dict]) -> dict:
    counts = {"fail": 0, "warning": 0}
    for result in service_results:
        for finding in result["findings"]:
            severity = finding["severity"]
            if severity in counts:
                counts[severity] += 1
    return counts


def _recommendation_summary(service_results: list[dict]) -> list[dict]:
    recommendations = []
    for result in service_results:
        for finding in result["findings"]:
            recommendations.append({
                "priority": (
                    "high" if finding["severity"] == "fail" else "medium"
                ),
                "service": result["service"],
                "code": finding["code"],
                "field": finding["field"],
                "recommendation": finding["recommendation"],
            })
    return recommendations


def run_compliance_workflow(
    submission: PermitSubmission,
    rule_pack_id: str = DEFAULT_RULE_PACK_ID,
) -> Dict[str, Any]:
    """Evaluate a submission through versioned federated services."""
    generated_at = datetime.now(timezone.utc)
    rule_pack = load_rule_pack(rule_pack_id)

    raw_events = [
        {
            "stage": "submission_validation",
            "status": "completed",
            "actor": "common-information-model",
            "detail": (
                "Submission accepted by the strict versioned Pydantic model."
            ),
        },
        {
            "stage": "rule_pack_resolution",
            "status": "completed",
            "actor": "rule-pack-registry",
            "detail": (
                f"Resolved {rule_pack['id']} version {rule_pack['version']}."
            ),
        },
    ]

    result_models = []
    for check_name in submission.requested_checks:
        definition = SERVICE_REGISTRY[check_name]
        result = definition.handler(submission, rule_pack_id)
        result_models.append(result)
        raw_events.append({
            "stage": f"service:{check_name.value}",
            "status": result.status.value,
            "actor": f"{check_name.value}-provider",
            "detail": (
                f"{result.checks_executed} configuration-driven checks "
                f"executed by {definition.title} v{definition.version}."
            ),
        })

    service_results = [
        result.model_dump(mode="json") for result in result_models
    ]
    statuses = {result.status for result in result_models}
    if ServiceStatus.failed in statuses:
        overall = ServiceStatus.failed
    elif ServiceStatus.warning in statuses:
        overall = ServiceStatus.warning
    else:
        overall = ServiceStatus.passed

    counts = _severity_counts(service_results)
    findings_count = counts["fail"] + counts["warning"]
    readiness_score = max(
        0,
        100 - counts["fail"] * 12 - counts["warning"] * 4,
    )
    completeness_score, missing_information = calculate_completeness(submission)

    raw_events.append({
        "stage": "aggregation",
        "status": "completed",
        "actor": "results-aggregator",
        "detail": (
            "Service findings, provenance, scores, and recommendations "
            "were consolidated."
        ),
    })
    audit_chain = build_hash_chain(raw_events)

    return {
        "report_version": "1.0",
        "project_id": submission.project_id,
        "submission_title": submission.submission_title,
        "submission_schema_version": submission.schema_version,
        "submission_sha256": _digest_submission(submission),
        "generated_at_utc": generated_at.isoformat(),
        "overall_status": overall.value,
        "prototype_readiness_score": readiness_score,
        "information_completeness_score": completeness_score,
        "missing_information_paths": missing_information,
        "rule_pack": {
            key: rule_pack.get(key)
            for key in [
                "id", "title", "version", "jurisdiction",
                "effective_from", "effective_to", "publisher",
                "source_type", "source_reference", "disclaimer",
            ]
        },
        "services_requested": [
            item.value for item in submission.requested_checks
        ],
        "summary": {
            "services_executed": len(service_results),
            "checks_executed": sum(
                result["checks_executed"] for result in service_results
            ),
            "findings": findings_count,
            "failures": counts["fail"],
            "warnings": counts["warning"],
        },
        "service_results": service_results,
        "recommendations": _recommendation_summary(service_results),
        "audit_chain": audit_chain,
        "audit_chain_verified": verify_hash_chain(audit_chain),
        "scoring_note": (
            "Illustrative metric: 100 minus 12 points per failure and "
            "4 points per warning."
        ),
        "disclaimer": rule_pack["disclaimer"],
    }
