from copy import deepcopy

from models.permit_models import PermitSubmission
from orchestration.compliance_orchestrator import (
    calculate_completeness,
    run_compliance_workflow,
)
from rules.rule_engine import DEFAULT_RULE_PACK_ID


def test_complete_workflow_runs_four_services(complete_submission):
    report = run_compliance_workflow(complete_submission)
    assert report["summary"]["services_executed"] == 4


def test_complete_workflow_runs_28_checks(complete_submission):
    report = run_compliance_workflow(complete_submission)
    assert report["summary"]["checks_executed"] == 28


def test_complete_workflow_passes(complete_submission):
    assert run_compliance_workflow(complete_submission)["overall_status"] == "pass"


def test_complete_workflow_is_100_percent_complete(complete_submission):
    score, missing = calculate_completeness(complete_submission)
    assert score == 100
    assert missing == []


def test_incomplete_workflow_fails(incomplete_submission):
    assert run_compliance_workflow(incomplete_submission)["overall_status"] == "fail"


def test_report_contains_rule_pack_metadata(complete_submission):
    report = run_compliance_workflow(complete_submission)
    assert report["rule_pack"]["id"] == DEFAULT_RULE_PACK_ID
    assert report["rule_pack"]["version"] == "2.0.0"


def test_report_has_stable_submission_hash(complete_submission):
    one = run_compliance_workflow(complete_submission)["submission_sha256"]
    two = run_compliance_workflow(complete_submission)["submission_sha256"]
    assert one == two
    assert len(one) == 64


def test_report_audit_chain_verifies(complete_submission):
    report = run_compliance_workflow(complete_submission)
    assert report["audit_chain_verified"] is True


def test_report_contains_recommendation_summary(incomplete_submission):
    report = run_compliance_workflow(incomplete_submission)
    assert report["recommendations"]
    assert {item["priority"] for item in report["recommendations"]} >= {"high"}


def test_subset_services_supported(complete_raw):
    raw = deepcopy(complete_raw)
    raw["requested_checks"] = ["geometry", "documents"]
    submission = PermitSubmission.model_validate(raw)
    report = run_compliance_workflow(submission)
    assert report["summary"]["services_executed"] == 2
    assert report["summary"]["checks_executed"] == 14


def test_unknown_rule_pack_raises(complete_submission):
    import pytest

    with pytest.raises(KeyError):
        run_compliance_workflow(complete_submission, "missing-pack")
