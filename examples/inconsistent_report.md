# Permit Readiness Report — OIVA-DEMO-003

**Submission:** Submission requiring information review
**Overall status:** WARNING
**Prototype readiness score:** 64/100
**Information completeness:** 78%
**Rule pack:** demo-nl-information-quality-2026 v2.0.0
**Jurisdiction:** Netherlands (demonstration only)
**Submission SHA-256:** `a4a2036ebcf6bec1c13ba94241ad65ce554dbbc7f77a4c8fcc97e9fd33fc5ae4`
**Audit chain verified:** True

## Summary

- Services executed: 4
- Checks executed: 28
- Failures: 0
- Warnings: 9

## Service findings

### Geometry and spatial consistency — WARNING
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **GEO-002 — High average storey height** (WARNING)
  - Field: `building.height_m`
  - Finding: Average storey height exceeds 6.0 m.
  - Recommendation: Verify double-height spaces and the declared storey count.
  - Source: No statutory authority; architecture demonstration only.

### Energy information completeness — WARNING
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **ENE-007 — Ventilation-system description missing** (WARNING)
  - Field: `building.energy_systems.ventilation_system`
  - Finding: Ventilation-system information is missing.
  - Recommendation: Describe the proposed natural or mechanical ventilation system.
  - Source: No statutory authority; architecture demonstration only.

### Fire-safety information completeness — WARNING
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **FIR-005 — Sprinkler information missing** (WARNING)
  - Field: `building.fire_safety.sprinkler_system`
  - Finding: Sprinkler information is missing for a building above 20 m.
  - Recommendation: State whether a sprinkler system is proposed.
  - Source: No statutory authority; architecture demonstration only.
- **FIR-006 — Evacuation provision requires review** (WARNING)
  - Field: `building.fire_safety.evacuation_routes`
  - Finding: A large residential submission reports fewer than 2 routes.
  - Recommendation: Review the evacuation strategy with the fire-safety professional.
  - Source: No statutory authority; architecture demonstration only.
- **FIR-007 — Fire-safety strategy document missing** (WARNING)
  - Field: `documents`
  - Finding: No identifiable fire-safety strategy document is registered.
  - Recommendation: Register the fire-safety strategy or report.
  - Source: No statutory authority; architecture demonstration only.

### Document package and exchange metadata — WARNING
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **DOC-002 — OpenBIM model not registered** (WARNING)
  - Field: `documents`
  - Finding: No IFC document is listed.
  - Recommendation: Add an IFC model or explain the alternative structured format.
  - Source: No statutory authority; architecture demonstration only.
- **DOC-003 — Energy report not identifiable** (WARNING)
  - Field: `documents`
  - Finding: No identifiable energy report is registered.
  - Recommendation: Register the energy report using a clear name and reference.
  - Source: No statutory authority; architecture demonstration only.
- **DOC-004 — Fire-safety report not identifiable** (WARNING)
  - Field: `documents`
  - Finding: No identifiable fire-safety report is registered.
  - Recommendation: Register the fire-safety strategy or report.
  - Source: No statutory authority; architecture demonstration only.
- **DOC-006 — Document issuer missing** (WARNING)
  - Field: `documents.issued_by`
  - Finding: One or more documents have no recorded issuer.
  - Recommendation: Record the organisation responsible for each document.
  - Source: No statutory authority; architecture demonstration only.

## Disclaimer

These are illustrative information-quality rules and are not official Dutch building regulations or legal determinations.
