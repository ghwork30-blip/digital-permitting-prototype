# Federated Digital Building-Permit Prototype

**Canonical unified release: 1.0.1**

This is the only project package you need. It combines all useful
capabilities from the earlier prototypes into one maintained codebase.

The project demonstrates how structured building-permit information could
be exchanged among applicants, independent checking providers, and
municipal reviewers through a traceable federated architecture.

> The 28 supplied rules are illustrative information-quality checks.
> They are not official Dutch regulations or legal decisions.


## Streamlit interface

The unified interface keeps all capabilities while presenting only three
top-level tabs:

1. **Review** — human-readable submission summary, federated evaluation,
   readiness and completeness indicators, prioritised recommendations,
   provider findings, traceability, and four download formats.
2. **Submission data** — raw JSON editing, strict Pydantic validation, and
   generated JSON Schema.
3. **Advanced tools** — service and rule registries, IFC adapter, SQLite
   history, architecture diagrams, API/CLI instructions, governance, and
   security evidence.

The UI accepts the current report schema and includes compatibility fallbacks
for earlier reports that used a top-level `findings_count` field.

## Retained capabilities

- strict, versioned common permit-information model;
- generated JSON Schema and OpenAPI contracts;
- four independently implemented provider services;
- 28 configuration-driven rules;
- rule provenance, jurisdiction, effective dates, and recommendations;
- federated service registry and workflow orchestration;
- information-completeness and transparent readiness indicators;
- submission SHA-256 fingerprint;
- hash-linked tamper-evident audit chain;
- SQLite evaluation history;
- lightweight IFC STEP adapter;
- RDF/Turtle semantic export;
- JSON, Markdown, CSV, and Turtle reports;
- Streamlit, FastAPI, and command-line interfaces;
- architecture, governance, security, and ArchiMate documentation;
- Docker, GitHub Actions, and Windows launch scripts;
- complete, incomplete, and inconsistent evaluation scenarios;
- CV-ready LaTeX entry and technological-design portfolio.

See `docs/feature_compatibility.md` for the full compatibility record.

## Windows: fastest start

1. Extract the ZIP.
2. Open the `digital-permitting-prototype` folder.
3. Double-click `setup_windows.bat`.
4. Double-click `run_app_windows.bat`.
5. Open `http://localhost:8501` if necessary.

You do not need to activate the virtual environment manually.

### Run tests

Double-click:

```text
run_tests_windows.bat
```

### Run the API

Double-click:

```text
run_api_windows.bat
```

Open:

```text
http://127.0.0.1:8000/docs
```

## Manual commands on Windows

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Tests:

```bat
.venv\Scripts\python.exe -m pytest
```

API:

```bat
.venv\Scripts\python.exe -m uvicorn api:app --reload
```

## Architecture

```text
Applicant / BIM author
    |
    v
Strict common information contract
    |
    v
Service registry and orchestrator
    |---- Geometry provider
    |---- Energy-information provider
    |---- Fire-safety-information provider
    |---- Document-exchange provider
    |
    v
Provenance-aware result aggregator
    |---- scores and recommendations
    |---- submission fingerprint
    |---- hash-linked audit chain
    |---- local evaluation history
    |
    v
Municipal decision-support outputs
```

## Rule pack

The included demonstration pack contains 28 rules:

| Service | Rules |
|---|---:|
| Geometry and spatial consistency | 7 |
| Energy information completeness | 7 |
| Fire-safety information completeness | 7 |
| Document package and exchange metadata | 7 |

Application release information is stored once in `project_meta.py`.
Schema, service, and rule-pack versions remain independent because they
are needed for reproducibility and interoperability.

## Interfaces

Streamlit:

```bash
python -m streamlit run app.py
```

FastAPI:

```bash
python -m uvicorn api:app --reload
```

Command line:

```bash
python cli.py data/sample_permit_submission.json           --format markdown           --output permit_report.md
```

Supported report formats:

```text
json
markdown
csv
turtle
```

## Main folders

```text
models/             common information model
rules/              configuration-driven rule packs
services/           federated checking providers
orchestration/      routing and result aggregation
audit/              hash-linked audit trail
persistence/        SQLite evaluation repository
interoperability/   lightweight IFC adapter
semantic/           RDF/Turtle export
reporting/          report renderers
contracts/          generated machine-readable contracts
docs/               architecture and governance evidence
security/           threat model
portfolio/          technological-design portfolio
tests/              automated verification
```

## Before publishing on GitHub

- Run and understand the application and tests.
- Change at least one rule and document your reasoning.
- Add screenshots and a short demonstration video.
- Explain your personal contribution.
- Keep the regulatory disclaimer visible.
- Use `cv_entry.tex` only after you can explain the architecture.

## License

MIT.
