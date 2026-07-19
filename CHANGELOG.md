# Changelog

## Unified Release 1.0.1

- restored the complete advanced feature set in a three-tab interface;
- fixed compatibility with the current `report["summary"]["findings"]` schema;
- retained fallbacks for earlier `findings_count` reports;
- grouped reviewer-facing, submission-data, and technical evidence workflows;
- preserved rule-pack inspection, IFC exchange, history, architecture,
  API/CLI, governance, security, audit, and semantic exports;
- verified the backend with all 84 automated tests.

## Unified Release 1.0.0

This canonical release consolidates the earlier prototypes into one
package named `digital-permitting-prototype`.

It retains:

- the original Streamlit workflow, common data model, three specialist
  services, examples, diagrams, ontology demonstration, tests, CV entry,
  and design portfolio;
- the later document service, FastAPI, CLI, scoring, recommendations,
  Windows scripts, Docker, continuous integration, and expanded
  documentation;
- the advanced configuration-driven rule engine, provenance, audit chain,
  SQLite history, IFC adapter, semantic exports, threat model, governance,
  traceability matrix, and ArchiMate mapping.

Application release metadata is now centralised in `project_meta.py`.
