from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import streamlit as st
from pydantic import ValidationError

from audit.hash_chain import verify_hash_chain
from interoperability.ifc_adapter import (
    suggest_submission_patch,
    summarise_ifc_text,
)
from models.permit_models import PermitSubmission
from orchestration.compliance_orchestrator import run_compliance_workflow
from persistence.repository import PermitRepository
from project_meta import PROJECT_DESCRIPTION, PROJECT_NAME, PROJECT_VERSION
from reporting.reporting import (
    report_as_json,
    report_as_markdown,
    report_findings_as_csv,
)
from rules.rule_engine import (
    DEFAULT_RULE_PACK_ID,
    available_rule_packs,
    load_rule_pack,
)
from semantic.exporter import report_to_turtle
from services.registry import public_service_catalog


BASE = Path(__file__).parent
DATA = BASE / "data"
DIAGRAMS = BASE / "diagrams"
repository = PermitRepository()


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_submission_text(path: Path) -> str:
    return read_text(path)


def report_counts(report: dict[str, Any]) -> dict[str, int]:
    """Return aggregate counts for both current and earlier report schemas."""
    summary = report.get("summary") or {}
    service_results = report.get("service_results") or []

    findings = summary.get("findings")
    if findings is None:
        findings = report.get("findings_count")
    if findings is None:
        findings = sum(
            len(result.get("findings") or [])
            for result in service_results
        )

    failures = summary.get("failures")
    warnings = summary.get("warnings")
    if failures is None or warnings is None:
        failures = 0
        warnings = 0
        for result in service_results:
            for finding in result.get("findings") or []:
                severity = str(finding.get("severity", "")).lower()
                if severity == "fail":
                    failures += 1
                elif severity == "warning":
                    warnings += 1

    checks = summary.get("checks_executed")
    if checks is None:
        checks = sum(
            int(result.get("checks_executed", 0))
            for result in service_results
        )

    services = summary.get("services_executed")
    if services is None:
        services = len(
            report.get("services_requested")
            or service_results
        )

    return {
        "services": int(services),
        "checks": int(checks),
        "findings": int(findings),
        "failures": int(failures),
        "warnings": int(warnings),
    }


def status_label(status: str) -> str:
    value = str(status).strip().lower()
    if value in {"pass", "passed"}:
        return "PASS"
    if value in {"warning", "warn"}:
        return "WARNING"
    return "FAIL"


def show_status(status: str) -> None:
    label = status_label(status)
    if label == "PASS":
        st.success("Overall status: PASS")
    elif label == "WARNING":
        st.warning("Overall status: WARNING")
    else:
        st.error("Overall status: FAIL")


def human_summary(raw: dict[str, Any]) -> None:
    building = raw.get("building") or {}
    location = raw.get("location") or {}
    applicant = raw.get("applicant") or {}

    st.subheader(raw.get("submission_title", "Untitled permit submission"))
    st.caption(f"Project ID: {raw.get('project_id', 'Not provided')}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Municipality", location.get("municipality", "—"))
    c2.metric("Use", str(building.get("use_type", "—")).replace("_", " ").title())
    c3.metric("Gross floor area", f"{building.get('gross_floor_area_m2', '—')} m²")
    c4.metric("Storeys", building.get("storeys", "—"))

    st.markdown(
        f"**Applicant:** {applicant.get('organisation', 'Not provided')}  \n"
        f"**Address:** {location.get('address', 'Not provided')}  \n"
        f"**Requested services:** "
        f"{', '.join(str(item).replace('_', ' ').title() for item in raw.get('requested_checks', [])) or 'None'}"
    )


def evaluation_error(exc: Exception) -> None:
    if isinstance(exc, json.JSONDecodeError):
        st.error(f"Invalid JSON: {exc}")
    elif isinstance(exc, ValidationError):
        st.error("The submission does not satisfy the common information model.")
        st.dataframe(
            [
                {
                    "Location": ".".join(str(part) for part in error["loc"]),
                    "Message": error["msg"],
                    "Type": error["type"],
                }
                for error in exc.errors()
            ],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.exception(exc)


st.set_page_config(
    page_title=PROJECT_NAME,
    page_icon="🏛️",
    layout="wide",
)

st.markdown(
    """
<style>
.block-container {padding-top: 1.15rem; padding-bottom: 3rem;}
.small-note {font-size: 0.86rem; color: #52606d;}
div[data-testid="stMetric"] {
    border: 1px solid #d8dee6;
    border-radius: 0.7rem;
    padding: 0.72rem;
}
.review-card {
    border: 1px solid #d8dee6;
    border-radius: 0.7rem;
    padding: 0.9rem 1rem;
    background: #f8fafc;
}
</style>
""",
    unsafe_allow_html=True,
)

st.title(PROJECT_NAME)
st.caption(PROJECT_DESCRIPTION)
st.warning(
    "Portfolio prototype only. The rule pack is illustrative and does not "
    "represent official Dutch building regulations or legal decisions."
)

sample_files = {
    "Complete demonstration": DATA / "sample_permit_submission.json",
    "Incomplete information": DATA / "incomplete_submission.json",
    "Inconsistent information": DATA / "inconsistent_submission.json",
}

packs = available_rule_packs()
pack_ids = [pack["id"] for pack in packs]

if "permit_json" not in st.session_state:
    st.session_state.permit_json = load_submission_text(
        sample_files["Complete demonstration"]
    )
if "last_report" not in st.session_state:
    st.session_state.last_report = None
if "last_submission" not in st.session_state:
    st.session_state.last_submission = None

with st.sidebar:
    st.header("Submission")
    selected_sample = st.selectbox("Example", list(sample_files))
    if st.button("Load selected example", use_container_width=True):
        st.session_state.permit_json = load_submission_text(
            sample_files[selected_sample]
        )
        st.session_state.last_report = None
        st.session_state.last_submission = None
        st.rerun()

    uploaded = st.file_uploader("Upload permit JSON", type=["json"])
    if uploaded is not None:
        uploaded_text = uploaded.read().decode("utf-8")
        if uploaded_text != st.session_state.permit_json:
            st.session_state.permit_json = uploaded_text
            st.session_state.last_report = None
            st.session_state.last_submission = None

    selected_pack = st.selectbox(
        "Rule pack",
        pack_ids,
        index=pack_ids.index(DEFAULT_RULE_PACK_ID),
    )
    save_result = st.checkbox("Save result to local history")

    st.divider()
    st.caption(f"Unified project release {PROJECT_VERSION}")
    st.caption(
        "Use Review for the decision-support workflow. Raw data and technical "
        "evidence are separated into the other tabs."
    )

review_tab, data_tab, advanced_tab = st.tabs(
    ["Review", "Submission data", "Advanced tools"]
)

with review_tab:
    try:
        preview_raw = json.loads(st.session_state.permit_json)
        human_summary(preview_raw)
    except json.JSONDecodeError:
        st.error("The current submission is not valid JSON. Correct it in Submission data.")

    st.divider()
    run_clicked = st.button(
        "Validate and run federated review",
        type="primary",
        use_container_width=True,
    )

    if run_clicked:
        try:
            raw = json.loads(st.session_state.permit_json)
            submission = PermitSubmission.model_validate(raw)
            report = run_compliance_workflow(submission, selected_pack)
            st.session_state.last_submission = submission.model_dump(mode="json")
            st.session_state.last_report = report

            if save_result:
                evaluation_id = repository.save(
                    st.session_state.last_submission,
                    report,
                )
                st.toast(f"Saved as evaluation #{evaluation_id}")
        except Exception as exc:
            st.session_state.last_report = None
            st.session_state.last_submission = None
            evaluation_error(exc)

    report = st.session_state.last_report
    submission_data = st.session_state.last_submission

    if report is None:
        st.info(
            "Run the review to see readiness, completeness, recommendations, "
            "provider findings, provenance, and downloadable reports."
        )
    else:
        show_status(report.get("overall_status", "fail"))
        counts = report_counts(report)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric(
            "Readiness",
            f"{report.get('prototype_readiness_score', '—')}/100",
        )
        m2.metric(
            "Completeness",
            f"{report.get('information_completeness_score', '—')}%",
        )
        m3.metric("Findings", counts["findings"])
        m4.metric("Checks", counts["checks"])

        completeness = report.get("information_completeness_score")
        if isinstance(completeness, (int, float)):
            st.progress(max(0.0, min(1.0, completeness / 100)))

        st.subheader("Priority actions")
        recommendations = report.get("recommendations") or []
        if recommendations:
            st.dataframe(
                [
                    {
                        "Priority": str(item.get("priority", "")).upper(),
                        "Provider": str(item.get("service", "")).replace("_", " ").title(),
                        "Code": item.get("code", ""),
                        "Field": item.get("field", ""),
                        "Recommended action": item.get("recommendation", ""),
                    }
                    for item in recommendations
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.success("No corrective actions were generated by the illustrative services.")

        missing = report.get("missing_information_paths") or []
        if missing:
            with st.expander("Missing or incomplete information"):
                st.code("\n".join(missing), language="text")

        st.subheader("Provider results")
        for service_result in report.get("service_results") or []:
            title = service_result.get(
                "title",
                str(service_result.get("service", "Provider")).replace("_", " ").title(),
            )
            label = f"{title} — {status_label(service_result.get('status', 'fail'))}"
            with st.expander(label, expanded=False):
                c1, c2, c3 = st.columns(3)
                c1.metric("Checks", service_result.get("checks_executed", 0))
                c2.metric(
                    "Service version",
                    service_result.get("service_version", "—"),
                )
                duration = service_result.get("duration_ms")
                c3.metric(
                    "Execution",
                    f"{duration:.3f} ms" if isinstance(duration, (int, float)) else "—",
                )

                findings = service_result.get("findings") or []
                if not findings:
                    st.success("No findings from this illustrative provider.")
                else:
                    st.dataframe(
                        [
                            {
                                "Code": item.get("code", ""),
                                "Severity": status_label(item.get("severity", "")),
                                "Title": item.get("title", ""),
                                "Field": item.get("field", ""),
                                "Recommendation": item.get("recommendation", ""),
                                "Source": item.get("source_reference", ""),
                            }
                            for item in findings
                        ],
                        use_container_width=True,
                        hide_index=True,
                    )

        st.subheader("Download consolidated outputs")
        json_report = report_as_json(report)
        markdown_report = report_as_markdown(report)
        csv_report = report_findings_as_csv(report)
        turtle = report_to_turtle(submission_data or {}, report)

        d1, d2 = st.columns(2)
        d1.download_button(
            "JSON report",
            json_report,
            file_name=f"{report.get('project_id', 'permit')}_report.json",
            mime="application/json",
            use_container_width=True,
        )
        d2.download_button(
            "Markdown report",
            markdown_report,
            file_name=f"{report.get('project_id', 'permit')}_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
        d3, d4 = st.columns(2)
        d3.download_button(
            "Findings CSV",
            csv_report,
            file_name=f"{report.get('project_id', 'permit')}_findings.csv",
            mime="text/csv",
            use_container_width=True,
        )
        d4.download_button(
            "RDF/Turtle export",
            turtle,
            file_name=f"{report.get('project_id', 'permit')}.ttl",
            mime="text/turtle",
            use_container_width=True,
        )

        with st.expander("Technical traceability"):
            rule_pack = report.get("rule_pack") or {}
            st.markdown(
                f"**Rule pack:** `{rule_pack.get('id', '—')}` "
                f"v{rule_pack.get('version', '—')}  \n"
                f"**Submission SHA-256:** "
                f"`{report.get('submission_sha256', '—')}`  \n"
                f"**Audit-chain verification:** "
                f"{'Verified' if report.get('audit_chain_verified') else 'Not verified'}"
            )
            audit_chain = report.get("audit_chain") or []
            if audit_chain:
                st.dataframe(
                    audit_chain,
                    use_container_width=True,
                    hide_index=True,
                )
                st.write(
                    "Independent verification:",
                    verify_hash_chain(audit_chain),
                )

with data_tab:
    st.subheader("Common information model")
    st.caption(
        "Edit the structured submission here. The Review tab presents the same "
        "information in a reviewer-oriented format."
    )

    permit_text = st.text_area(
        "Permit JSON",
        key="permit_json",
        height=560,
    )

    v1, v2 = st.columns(2)
    if v1.button("Validate data contract", use_container_width=True):
        try:
            raw = json.loads(permit_text)
            PermitSubmission.model_validate(raw)
            st.success("The submission satisfies the common information model.")
        except Exception as exc:
            evaluation_error(exc)

    schema = PermitSubmission.model_json_schema()
    v2.download_button(
        "Download JSON Schema",
        json.dumps(schema, indent=2),
        file_name="permit_submission_schema.json",
        mime="application/json",
        use_container_width=True,
    )

    with st.expander("Inspect generated JSON Schema"):
        st.json(schema)

with advanced_tab:
    tool = st.selectbox(
        "Technical evidence",
        [
            "Service and rule registry",
            "IFC adapter",
            "Evaluation history",
            "Architecture",
            "API and CLI",
            "Governance and security",
        ],
        label_visibility="collapsed",
    )

    if tool == "Service and rule registry":
        st.subheader("Federated service catalogue")
        st.dataframe(
            public_service_catalog(),
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Versioned rule-pack registry")
        pack = load_rule_pack(selected_pack)
        metadata = {
            key: pack.get(key)
            for key in [
                "id",
                "title",
                "version",
                "jurisdiction",
                "effective_from",
                "effective_to",
                "publisher",
                "source_type",
                "source_reference",
            ]
        }
        st.json(metadata)
        st.warning(pack["disclaimer"])

        service_choice = st.selectbox(
            "Inspect service rules",
            list(pack["services"].keys()),
        )
        rules = pack["services"][service_choice]["rules"]
        st.dataframe(
            [
                {
                    "Code": rule["code"],
                    "Title": rule["title"],
                    "Predicate": rule["predicate"],
                    "Severity": rule["severity"],
                    "Field": rule.get("field", ""),
                }
                for rule in rules
            ],
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download rule pack",
            json.dumps(pack, indent=2),
            file_name=f"{pack['id']}.json",
            mime="application/json",
        )

    elif tool == "IFC adapter":
        st.subheader("Lightweight IFC exchange adapter")
        st.caption(
            "Adapter-boundary demonstration only; this is not a full IFC "
            "geometry or compliance parser."
        )
        sample_ifc = read_text(DATA / "sample_building.ifc")
        ifc_upload = st.file_uploader("Upload IFC STEP file", type=["ifc"])
        ifc_text = (
            ifc_upload.read().decode("utf-8", errors="replace")
            if ifc_upload is not None
            else sample_ifc
        )
        st.text_area("IFC preview", ifc_text, height=300)
        if st.button("Summarise IFC exchange file"):
            summary = summarise_ifc_text(ifc_text)
            st.subheader("Extracted summary")
            st.json(summary)
            st.subheader("Suggested permit-data patch")
            st.json(suggest_submission_patch(summary))

    elif tool == "Evaluation history":
        st.subheader("Local prototype evaluation history")
        history = repository.list_evaluations(100)
        if not history:
            st.info(
                "No saved evaluations. Enable the save option in the sidebar "
                "before running a review."
            )
        else:
            st.dataframe(history, use_container_width=True, hide_index=True)
            evaluation_id = st.number_input(
                "Open evaluation ID",
                min_value=1,
                step=1,
            )
            if st.button("Load saved evaluation"):
                record = repository.get_evaluation(int(evaluation_id))
                if record is None:
                    st.error("Evaluation not found.")
                else:
                    st.json(record)

    elif tool == "Architecture":
        st.subheader("System context")
        st.image(str(DIAGRAMS / "system_context.svg"))
        st.subheader("Component architecture")
        st.image(str(DIAGRAMS / "component_architecture.svg"))
        st.subheader("Submission sequence")
        st.image(str(DIAGRAMS / "submission_sequence.svg"))
        st.subheader("Introductory ArchiMate-style mapping")
        st.markdown(read_text(BASE / "docs" / "archimate_mapping.md"))

    elif tool == "API and CLI":
        st.subheader("FastAPI")
        st.code("python -m uvicorn api:app --reload", language="bash")
        st.code("http://127.0.0.1:8000/docs", language="text")
        st.write(
            "Endpoints support validation, evaluation, storage, rule packs, "
            "IFC summaries, history, and RDF/Turtle export."
        )
        st.subheader("Command line")
        st.code(
            "python cli.py data/sample_permit_submission.json "
            "--format turtle --output evaluation.ttl",
            language="bash",
        )

    else:
        st.subheader("Governance and security evidence")
        for filename in [
            "data_governance.md",
            "requirements_traceability_matrix.md",
            "architecture_decisions.md",
        ]:
            with st.expander(
                filename.replace("_", " ").replace(".md", "").title()
            ):
                st.markdown(read_text(BASE / "docs" / filename))
        with st.expander("Threat model"):
            st.markdown(read_text(BASE / "security" / "threat_model.md"))
