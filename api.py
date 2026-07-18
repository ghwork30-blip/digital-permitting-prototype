from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from interoperability.ifc_adapter import (
    suggest_submission_patch,
    summarise_ifc_text,
)
from models.permit_models import PermitSubmission
from project_meta import PROJECT_DESCRIPTION, PROJECT_NAME, PROJECT_VERSION
from orchestration.compliance_orchestrator import (
    calculate_completeness,
    run_compliance_workflow,
)
from persistence.repository import PermitRepository
from rules.rule_engine import (
    DEFAULT_RULE_PACK_ID,
    available_rule_packs,
    load_rule_pack,
)
from semantic.exporter import report_to_turtle
from services.registry import public_service_catalog


app = FastAPI(
    title=f"{PROJECT_NAME} API",
    version=PROJECT_VERSION,
    description=PROJECT_DESCRIPTION,
)
repository = PermitRepository()


class ValidationResponse(BaseModel):
    valid: bool
    project_id: str
    information_completeness_score: int
    missing_information_paths: list[str]


class IFCTextRequest(BaseModel):
    ifc_text: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": PROJECT_VERSION}


@app.get("/services")
def services() -> list[dict]:
    return public_service_catalog()


@app.get("/rule-packs")
def rule_packs() -> list[dict]:
    return available_rule_packs()


@app.get("/rule-packs/{rule_pack_id}")
def rule_pack(rule_pack_id: str) -> dict:
    try:
        return load_rule_pack(rule_pack_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/validate", response_model=ValidationResponse)
def validate_submission(submission: PermitSubmission) -> ValidationResponse:
    score, missing = calculate_completeness(submission)
    return ValidationResponse(
        valid=True,
        project_id=submission.project_id,
        information_completeness_score=score,
        missing_information_paths=missing,
    )


@app.post("/evaluate")
def evaluate_submission(
    submission: PermitSubmission,
    rule_pack_id: str = Query(DEFAULT_RULE_PACK_ID),
) -> dict:
    try:
        return run_compliance_workflow(submission, rule_pack_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/evaluate-and-store")
def evaluate_and_store(
    submission: PermitSubmission,
    rule_pack_id: str = Query(DEFAULT_RULE_PACK_ID),
) -> dict:
    report = run_compliance_workflow(submission, rule_pack_id)
    evaluation_id = repository.save(
        submission.model_dump(mode="json"),
        report,
    )
    return {"evaluation_id": evaluation_id, "report": report}


@app.get("/evaluations")
def evaluations(limit: int = Query(50, ge=1, le=500)) -> list[dict]:
    return repository.list_evaluations(limit)


@app.get("/evaluations/{evaluation_id}")
def evaluation(evaluation_id: int) -> dict:
    record = repository.get_evaluation(evaluation_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return record


@app.post("/ifc/summary")
def ifc_summary(request: IFCTextRequest) -> dict:
    summary = summarise_ifc_text(request.ifc_text)
    return {
        "summary": summary,
        "suggested_submission_patch": suggest_submission_patch(summary),
    }


@app.post("/exports/turtle", response_class=PlainTextResponse)
def turtle_export(
    submission: PermitSubmission,
    rule_pack_id: str = Query(DEFAULT_RULE_PACK_ID),
) -> str:
    report = run_compliance_workflow(submission, rule_pack_id)
    return report_to_turtle(
        submission.model_dump(mode="json"),
        report,
    )
