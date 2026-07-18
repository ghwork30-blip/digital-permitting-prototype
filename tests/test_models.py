from copy import deepcopy

import pytest
from pydantic import ValidationError

from models.permit_models import PermitSubmission


def test_complete_sample_validates(complete_raw):
    assert PermitSubmission.model_validate(complete_raw).project_id == "OIVA-DEMO-001"


def test_schema_version_is_preserved(complete_submission):
    assert complete_submission.schema_version == "1.1"


def test_four_requested_services_are_supported(complete_submission):
    assert len(complete_submission.requested_checks) == 4


def test_unknown_fields_are_rejected(complete_raw):
    raw = deepcopy(complete_raw)
    raw["unexpected"] = True
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_conditioned_area_cannot_exceed_gross(complete_raw):
    raw = deepcopy(complete_raw)
    raw["building"]["conditioned_floor_area_m2"] = 2000
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_footprint_cannot_exceed_gross(complete_raw):
    raw = deepcopy(complete_raw)
    raw["building"]["footprint_area_m2"] = 2000
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_basement_storeys_cannot_exceed_storeys(complete_raw):
    raw = deepcopy(complete_raw)
    raw["building"]["basement_storeys"] = 10
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_requested_checks_must_be_unique(complete_raw):
    raw = deepcopy(complete_raw)
    raw["requested_checks"] = ["geometry", "geometry"]
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_document_references_must_be_unique(complete_raw):
    raw = deepcopy(complete_raw)
    raw["documents"][1]["reference"] = raw["documents"][0]["reference"]
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_project_id_pattern_is_enforced(complete_raw):
    raw = deepcopy(complete_raw)
    raw["project_id"] = "!"
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_invalid_email_is_rejected(complete_raw):
    raw = deepcopy(complete_raw)
    raw["applicant"]["email"] = "bad-email"
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_latitude_range_is_enforced(complete_raw):
    raw = deepcopy(complete_raw)
    raw["location"]["latitude"] = 100
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)


def test_controlled_building_use_is_enforced(complete_raw):
    raw = deepcopy(complete_raw)
    raw["building"]["use_type"] = "spaceship"
    with pytest.raises(ValidationError):
        PermitSubmission.model_validate(raw)
