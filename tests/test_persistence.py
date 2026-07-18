from persistence.repository import PermitRepository
from orchestration.compliance_orchestrator import run_compliance_workflow


def test_repository_saves_and_lists(tmp_path, complete_submission):
    repository = PermitRepository(tmp_path / "history.db")
    report = run_compliance_workflow(complete_submission)
    evaluation_id = repository.save(
        complete_submission.model_dump(mode="json"),
        report,
    )
    assert evaluation_id == 1
    rows = repository.list_evaluations()
    assert rows[0]["project_id"] == "OIVA-DEMO-001"


def test_repository_retrieves_full_record(tmp_path, complete_submission):
    repository = PermitRepository(tmp_path / "history.db")
    report = run_compliance_workflow(complete_submission)
    evaluation_id = repository.save(
        complete_submission.model_dump(mode="json"),
        report,
    )
    record = repository.get_evaluation(evaluation_id)
    assert record["submission"]["project_id"] == "OIVA-DEMO-001"
    assert record["report"]["overall_status"] == "pass"


def test_repository_returns_none_for_missing(tmp_path):
    repository = PermitRepository(tmp_path / "history.db")
    assert repository.get_evaluation(999) is None


def test_repository_respects_list_limit(tmp_path, complete_submission):
    repository = PermitRepository(tmp_path / "history.db")
    report = run_compliance_workflow(complete_submission)
    for _ in range(3):
        repository.save(complete_submission.model_dump(mode="json"), report)
    assert len(repository.list_evaluations(limit=2)) == 2
