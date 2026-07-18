from __future__ import annotations

from urllib.parse import quote


def _literal(value) -> str:
    if isinstance(value, bool):
        return f'"{str(value).lower()}"^^<http://www.w3.org/2001/XMLSchema#boolean>'
    if isinstance(value, (int, float)):
        return f'"{value}"^^<http://www.w3.org/2001/XMLSchema#decimal>'
    escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def report_to_turtle(submission: dict, report: dict) -> str:
    base = "https://example.org/permit/"
    project_uri = f"<{base}{quote(report['project_id'])}>"
    lines = [
        "@prefix permit: <https://example.org/permit#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        f"{project_uri} a permit:PermitSubmission ;",
        f"    permit:projectId {_literal(report['project_id'])} ;",
        f"    permit:overallStatus {_literal(report['overall_status'])} ;",
        f"    permit:rulePack {_literal(report['rule_pack']['id'])} ;",
        f"    permit:submissionHash {_literal(report['submission_sha256'])} ;",
        f"    permit:grossFloorArea {_literal(submission['building']['gross_floor_area_m2'])} ;",
        f"    permit:conditionedFloorArea {_literal(submission['building']['conditioned_floor_area_m2'])} ;",
        f"    permit:storeys {_literal(submission['building']['storeys'])} .",
        "",
    ]

    for service in report["service_results"]:
        for finding in service["findings"]:
            finding_uri = (
                f"<{base}{quote(report['project_id'])}/finding/"
                f"{quote(finding['code'])}>"
            )
            lines.extend([
                f"{finding_uri} a permit:Finding ;",
                f"    permit:code {_literal(finding['code'])} ;",
                f"    permit:severity {_literal(finding['severity'])} ;",
                f"    permit:field {_literal(finding['field'])} ;",
                f"    permit:message {_literal(finding['message'])} ;",
                f"    permit:belongsTo {project_uri} .",
                "",
            ])
    return "\n".join(lines)
