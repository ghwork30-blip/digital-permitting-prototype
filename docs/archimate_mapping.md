# Introductory ArchiMate Mapping

This file documents an introductory mapping rather than claiming advanced
ArchiMate expertise.

## Business layer

- **Applicant / Designer** — business actor
- **Municipal Reviewer** — business actor
- **Permit Assessment** — business process
- **Compliance Review** — business service

## Application layer

- **Submission Portal** — application component
- **Common Information Validator** — application service
- **Workflow Orchestrator** — application component
- **Service Registry** — application component
- **Compliance Provider Adapter** — application interface
- **Municipal Report Service** — application service

## Data objects

- Permit Submission
- BIM/IFC Model
- Rule Pack
- Service Finding
- Consolidated Report
- Audit Event

## Technology layer

- Web application runtime
- API gateway
- Provider services
- SQLite demonstration repository
- Future identity provider and message broker
