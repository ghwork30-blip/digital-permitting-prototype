# Version Merge Record

This release was built by comparing the uploaded project packages and using
the most complete backend as the canonical base.

## Retained UI and workflow capabilities

- reviewer-oriented permit summary;
- complete, incomplete, and inconsistent examples;
- JSON upload and editing;
- strict common data-contract validation;
- federated evaluation through four providers;
- readiness, completeness, checks, failures, warnings, and findings;
- prioritised recommendations;
- service versions, timings, findings, and source references;
- JSON, Markdown, CSV, and RDF/Turtle downloads;
- rule-pack registry and rule inspection;
- service catalogue;
- lightweight IFC adapter;
- SQLite evaluation history;
- architecture and ArchiMate evidence;
- FastAPI and command-line guidance;
- governance, traceability, architecture-decision, and threat-model documents;
- SHA-256 submission fingerprint and hash-linked audit-chain verification.

## Compatibility correction

The current orchestrator stores the aggregate findings count at:

```python
report["summary"]["findings"]
```

Earlier interfaces expected:

```python
report["findings_count"]
```

The unified interface reads the current field first, then falls back to the
earlier field, and finally derives the count from provider findings. This
prevents the Streamlit `KeyError: 'findings_count'`.

## Verification

All 84 automated tests pass after the merge, and `app.py` compiles without
syntax errors.
