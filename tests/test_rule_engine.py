from copy import deepcopy

import pytest

from models.permit_models import PermitSubmission
from rules.rule_engine import (
    DEFAULT_RULE_PACK_ID,
    available_rule_packs,
    evaluate_service,
    load_rule_pack,
)


def codes(result) -> set[str]:
    return {item.code for item in result.findings}


def test_default_rule_pack_loads():
    pack = load_rule_pack(DEFAULT_RULE_PACK_ID)
    assert pack["version"] == "2.0.0"


def test_rule_pack_has_provenance():
    pack = load_rule_pack(DEFAULT_RULE_PACK_ID)
    assert pack["jurisdiction"]
    assert pack["source_reference"]
    assert pack["effective_from"]


def test_rule_pack_has_28_rules():
    pack = load_rule_pack(DEFAULT_RULE_PACK_ID)
    count = sum(len(service["rules"]) for service in pack["services"].values())
    assert count == 28


def test_only_one_rule_pack_is_registered():
    packs = available_rule_packs()
    assert len(packs) == 1
    assert packs[0]["id"] == DEFAULT_RULE_PACK_ID


def test_unknown_rule_pack_raises():
    with pytest.raises(KeyError):
        load_rule_pack("does-not-exist")


def test_complete_geometry_passes(complete_submission):
    assert evaluate_service(complete_submission, "geometry").status.value == "pass"


def test_incomplete_geometry_warns(incomplete_submission):
    result = evaluate_service(incomplete_submission, "geometry")
    assert "GEO-003" in codes(result)
    assert "GEO-007" in codes(result)


def test_inconsistent_geometry_detects_height(inconsistent_submission):
    assert "GEO-002" in codes(
        evaluate_service(inconsistent_submission, "geometry")
    )


def test_incomplete_energy_fails(incomplete_submission):
    result = evaluate_service(incomplete_submission, "energy")
    assert result.status.value == "fail"
    assert {"ENE-001", "ENE-002", "ENE-003", "ENE-005"}.issubset(codes(result))


def test_missing_ventilation_is_configured_warning(complete_raw):
    raw = deepcopy(complete_raw)
    raw["building"]["energy_systems"]["ventilation_system"] = None
    submission = PermitSubmission.model_validate(raw)
    assert "ENE-007" in codes(evaluate_service(submission, "energy"))


def test_large_residential_route_rule(inconsistent_submission):
    assert "FIR-006" in codes(
        evaluate_service(inconsistent_submission, "fire_safety")
    )


def test_missing_fire_document_rule(inconsistent_submission):
    assert "FIR-007" in codes(
        evaluate_service(inconsistent_submission, "fire_safety")
    )


def test_missing_ifc_document_rule(inconsistent_submission):
    assert "DOC-002" in codes(
        evaluate_service(inconsistent_submission, "documents")
    )


def test_finding_contains_rule_provenance(incomplete_submission):
    result = evaluate_service(incomplete_submission, "energy")
    finding = result.findings[0]
    assert finding.rule_pack_id == DEFAULT_RULE_PACK_ID
    assert finding.rule_pack_version == "2.0.0"
    assert finding.source_reference


def test_service_result_contains_pack_version(complete_submission):
    result = evaluate_service(complete_submission, "geometry")
    assert result.rule_pack_version == "2.0.0"


def test_unsupported_predicate_is_rejected(monkeypatch, complete_submission):
    import rules.rule_engine as engine

    fake_pack = {
        "id": "fake",
        "version": "1",
        "source_type": "illustrative",
        "source_reference": "fake",
        "services": {
            "geometry": {
                "title": "Fake",
                "version": "1",
                "rules": [{
                    "code": "X",
                    "title": "X",
                    "predicate": "unsupported",
                    "severity": "warning",
                    "field": "building.height_m",
                    "message": "X",
                    "recommendation": "X",
                }],
            }
        },
    }
    monkeypatch.setattr(engine, "load_rule_pack", lambda _: fake_pack)
    with pytest.raises(ValueError):
        engine.evaluate_service(complete_submission, "geometry", "fake")
