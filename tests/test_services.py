from services.document_service import check_documents
from services.energy_service import check_energy_information
from services.fire_safety_service import check_fire_safety_information
from services.geometry_service import check_geometry


def test_each_service_executes_seven_rules(complete_submission):
    results = [
        check_geometry(complete_submission),
        check_energy_information(complete_submission),
        check_fire_safety_information(complete_submission),
        check_documents(complete_submission),
    ]
    assert all(result.checks_executed == 7 for result in results)


def test_complete_services_all_pass(complete_submission):
    results = [
        check_geometry(complete_submission),
        check_energy_information(complete_submission),
        check_fire_safety_information(complete_submission),
        check_documents(complete_submission),
    ]
    assert {result.status.value for result in results} == {"pass"}


def test_incomplete_energy_fails(incomplete_submission):
    assert check_energy_information(incomplete_submission).status.value == "fail"


def test_incomplete_fire_fails(incomplete_submission):
    assert check_fire_safety_information(incomplete_submission).status.value == "fail"


def test_incomplete_documents_fail(incomplete_submission):
    assert check_documents(incomplete_submission).status.value == "fail"


def test_inconsistent_geometry_warns(inconsistent_submission):
    assert check_geometry(inconsistent_submission).status.value == "warning"


def test_service_versions_are_two(complete_submission):
    assert check_geometry(complete_submission).service_version == "2.0"
    assert check_documents(complete_submission).service_version == "2.0"


def test_findings_have_recommendations(incomplete_submission):
    result = check_energy_information(incomplete_submission)
    assert all(item.recommendation for item in result.findings)
