from __future__ import annotations

import json
from pathlib import Path

import streamlit as st
from pydantic import ValidationError

from models.permit_models import PermitSubmission
from orchestration.compliance_orchestrator import run_compliance_workflow


st.set_page_config(
    page_title="Federated Digital Building-Permit Prototype",
    page_icon="🏗️",
    layout="wide",
)

st.title("Federated Digital Building-Permit Prototype")
st.caption(
    "A proof-of-concept for structured permit submissions, modular compliance "
    "services, and consolidated municipal decision support."
)

st.warning(
    "Illustrative validation rules only. This prototype does not provide "
    "official legal, safety, or regulatory determinations."
)

sample_path = Path(__file__).parent / "data" / "sample_permit_submission.json"
sample_data = sample_path.read_text(encoding="utf-8")

uploaded = st.file_uploader("Upload a permit submission", type=["json"])
with st.expander("Or paste JSON"):
    pasted = st.text_area("Permit JSON", value=sample_data, height=360)

run_clicked = st.button("Validate and run requested checks", type="primary")

if run_clicked:
    try:
        raw = json.loads(uploaded.read().decode("utf-8")) if uploaded else json.loads(pasted)
        submission = PermitSubmission.model_validate(raw)
        report = run_compliance_workflow(submission)

        status = report["overall_status"]
        if status == "pass":
            st.success("Overall status: PASS")
        elif status == "warning":
            st.warning("Overall status: WARNING")
        else:
            st.error("Overall status: FAIL")

        c1, c2, c3 = st.columns(3)
        c1.metric("Requested services", len(report["services_requested"]))
        c2.metric("Findings", report["findings_count"])
        c3.metric("Project", report["project_id"])

        st.subheader("Service results")
        for service_result in report["service_results"]:
            with st.expander(
                f"{service_result['service'].replace('_', ' ').title()} — "
                f"{service_result['status'].upper()}",
                expanded=True,
            ):
                if not service_result["findings"]:
                    st.success("No findings from this illustrative service.")
                else:
                    st.dataframe(service_result["findings"], use_container_width=True)

        st.subheader("Consolidated municipal report")
        st.json(report)
        st.download_button(
            "Download consolidated report",
            data=json.dumps(report, indent=2),
            file_name=f"{report['project_id']}_compliance_report.json",
            mime="application/json",
        )

    except json.JSONDecodeError as exc:
        st.error(f"Invalid JSON: {exc}")
    except ValidationError as exc:
        st.error("The submission does not satisfy the common information model.")
        st.json(exc.errors())
    except Exception as exc:
        st.exception(exc)

st.divider()
st.subheader("Architecture")
st.markdown(
    """
1. The applicant submits structured building information.
2. The common data model validates syntax and cross-field consistency.
3. The orchestrator routes the submission to independent mock services.
4. Each service returns a standardised result.
5. The platform consolidates the results for municipal review.
"""
)
