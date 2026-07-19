from pathlib import Path

from fastapi.testclient import TestClient

from api import app


client = TestClient(app)
DATA = Path(__file__).parents[1] / "data"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["version"] == "1.0.1"


def test_services_endpoint_returns_four():
    response = client.get("/services")
    assert response.status_code == 200
    assert len(response.json()) == 4


def test_rule_packs_endpoint():
    response = client.get("/rule-packs")
    assert response.status_code == 200
    assert response.json()[0]["version"] == "2.0.0"


def test_rule_pack_detail_endpoint():
    response = client.get(
        "/rule-packs/demo-nl-information-quality-2026"
    )
    assert response.status_code == 200
    assert response.json()["jurisdiction"]


def test_missing_rule_pack_returns_404():
    assert client.get("/rule-packs/nope").status_code == 404


def test_validate_endpoint(complete_raw):
    response = client.post("/validate", json=complete_raw)
    assert response.status_code == 200
    assert response.json()["information_completeness_score"] == 100


def test_evaluate_endpoint_runs_28_checks(complete_raw):
    response = client.post("/evaluate", json=complete_raw)
    assert response.status_code == 200
    assert response.json()["summary"]["checks_executed"] == 28


def test_invalid_submission_returns_422(complete_raw):
    complete_raw["building"]["conditioned_floor_area_m2"] = 999999
    assert client.post("/evaluate", json=complete_raw).status_code == 422


def test_ifc_summary_endpoint():
    text = (DATA / "sample_building.ifc").read_text(encoding="utf-8")
    response = client.post("/ifc/summary", json={"ifc_text": text})
    assert response.status_code == 200
    assert response.json()["summary"]["storey_count"] == 4


def test_turtle_endpoint(complete_raw):
    response = client.post("/exports/turtle", json=complete_raw)
    assert response.status_code == 200
    assert "permit:PermitSubmission" in response.text
