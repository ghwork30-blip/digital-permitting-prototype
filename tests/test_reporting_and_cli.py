import json
from pathlib import Path

from cli import main
from orchestration.compliance_orchestrator import run_compliance_workflow
from reporting.reporting import (
    report_as_json,
    report_as_markdown,
    report_findings_as_csv,
)


DATA = Path(__file__).parents[1] / "data"


def test_json_report_is_valid(complete_submission):
    report = run_compliance_workflow(complete_submission)
    assert json.loads(report_as_json(report))["report_version"] == "1.0"


def test_markdown_contains_provenance(complete_submission):
    report = run_compliance_workflow(complete_submission)
    markdown = report_as_markdown(report)
    assert "Rule pack" in markdown
    assert "Audit chain verified" in markdown


def test_csv_has_header(incomplete_submission):
    report = run_compliance_workflow(incomplete_submission)
    csv_text = report_findings_as_csv(report)
    assert "project_id,service,service_version" in csv_text
    assert "ENE-001" in csv_text


def test_cli_writes_json(tmp_path):
    output = tmp_path / "report.json"
    assert main([
        str(DATA / "sample_permit_submission.json"),
        "--output", str(output),
    ]) == 0
    assert json.loads(output.read_text(encoding="utf-8"))["overall_status"] == "pass"


def test_cli_writes_markdown(tmp_path):
    output = tmp_path / "report.md"
    assert main([
        str(DATA / "sample_permit_submission.json"),
        "--format", "markdown",
        "--output", str(output),
    ]) == 0
    assert "Permit Readiness Report" in output.read_text(encoding="utf-8")


def test_cli_writes_csv(tmp_path):
    output = tmp_path / "report.csv"
    assert main([
        str(DATA / "incomplete_submission.json"),
        "--format", "csv",
        "--output", str(output),
    ]) == 0
    assert "ENE-001" in output.read_text(encoding="utf-8")


def test_cli_writes_turtle(tmp_path):
    output = tmp_path / "report.ttl"
    assert main([
        str(DATA / "sample_permit_submission.json"),
        "--format", "turtle",
        "--output", str(output),
    ]) == 0
    assert "permit:PermitSubmission" in output.read_text(encoding="utf-8")


def test_cli_missing_file_returns_two(tmp_path):
    assert main([str(tmp_path / "missing.json")]) == 2
