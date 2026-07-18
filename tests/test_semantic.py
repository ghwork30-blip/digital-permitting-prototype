from orchestration.compliance_orchestrator import run_compliance_workflow
from semantic.exporter import report_to_turtle


def test_turtle_contains_project(complete_submission):
    report = run_compliance_workflow(complete_submission)
    turtle = report_to_turtle(
        complete_submission.model_dump(mode="json"),
        report,
    )
    assert "OIVA-DEMO-001" in turtle


def test_turtle_contains_rule_pack(complete_submission):
    report = run_compliance_workflow(complete_submission)
    turtle = report_to_turtle(
        complete_submission.model_dump(mode="json"),
        report,
    )
    assert "permit:rulePack" in turtle


def test_turtle_contains_findings(incomplete_submission):
    report = run_compliance_workflow(incomplete_submission)
    turtle = report_to_turtle(
        incomplete_submission.model_dump(mode="json"),
        report,
    )
    assert "permit:Finding" in turtle
    assert "ENE-001" in turtle
