from __future__ import annotations

import csv
import io
import json
from typing import Any, Dict


def report_as_json(report: Dict[str, Any]) -> str:
    return json.dumps(report, indent=2, ensure_ascii=False)


def report_as_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    pack = report["rule_pack"]
    lines = [
        f"# Permit Readiness Report — {report['project_id']}",
        "",
        f"**Submission:** {report['submission_title']}",
        f"**Overall status:** {report['overall_status'].upper()}",
        f"**Prototype readiness score:** {report['prototype_readiness_score']}/100",
        f"**Information completeness:** {report['information_completeness_score']}%",
        f"**Rule pack:** {pack['id']} v{pack['version']}",
        f"**Jurisdiction:** {pack['jurisdiction']}",
        f"**Submission SHA-256:** `{report['submission_sha256']}`",
        f"**Audit chain verified:** {report['audit_chain_verified']}",
        "",
        "## Summary",
        "",
        f"- Services executed: {summary['services_executed']}",
        f"- Checks executed: {summary['checks_executed']}",
        f"- Failures: {summary['failures']}",
        f"- Warnings: {summary['warnings']}",
        "",
        "## Service findings",
        "",
    ]

    for service in report["service_results"]:
        lines.append(
            f"### {service['title']} — {service['status'].upper()}"
        )
        lines.append(
            f"_Service {service['service_version']}; "
            f"rule pack {service['rule_pack_id']} "
            f"v{service['rule_pack_version']}._"
        )
        if not service["findings"]:
            lines.append("- No findings.")
        else:
            for item in service["findings"]:
                lines.extend([
                    f"- **{item['code']} — {item['title']}** "
                    f"({item['severity'].upper()})",
                    f"  - Field: `{item['field']}`",
                    f"  - Finding: {item['message']}",
                    f"  - Recommendation: {item['recommendation']}",
                    f"  - Source: {item['source_reference']}",
                ])
        lines.append("")

    lines.extend([
        "## Disclaimer",
        "",
        report["disclaimer"],
        "",
    ])
    return "\n".join(lines)


def report_findings_as_csv(report: Dict[str, Any]) -> str:
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=[
            "project_id", "service", "service_version", "code",
            "severity", "title", "field", "message",
            "recommendation", "rule_pack_id", "rule_pack_version",
        ],
    )
    writer.writeheader()
    for service in report["service_results"]:
        for finding in service["findings"]:
            writer.writerow({
                "project_id": report["project_id"],
                "service": service["service"],
                "service_version": service["service_version"],
                "code": finding["code"],
                "severity": finding["severity"],
                "title": finding["title"],
                "field": finding["field"],
                "message": finding["message"],
                "recommendation": finding["recommendation"],
                "rule_pack_id": finding["rule_pack_id"],
                "rule_pack_version": finding["rule_pack_version"],
            })
    return output.getvalue()
