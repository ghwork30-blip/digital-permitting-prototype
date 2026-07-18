# Architecture Decision Record

## ADR-001 — Use a strict common information model

**Decision:** Use Pydantic with unknown fields forbidden.

**Reason:** A federated system requires predictable inputs. Rejecting unknown
fields exposes version mismatches rather than silently ignoring information.

## ADR-002 — Separate services from orchestration

**Decision:** Each checking domain implements the same service-result contract.

**Reason:** Independent providers can evolve separately while the platform
continues to aggregate standardised responses.

## ADR-003 — Use a registry for service discovery

**Decision:** The orchestrator resolves requested checks through a service registry.

**Reason:** New services can be added without embedding domain logic in the
workflow controller.

## ADR-004 — Preserve traceability

**Decision:** Reports include submission digest, service versions, finding codes,
data paths and an audit trail.

**Reason:** Municipal reviewers need to know what information was assessed and
which service produced each result.

## ADR-005 — Keep rules explicitly illustrative

**Decision:** Every finding and report includes a research-use disclaimer.

**Reason:** The prototype demonstrates architecture and information exchange,
not legally authoritative compliance.
