# Permit Readiness Report — OIVA-DEMO-002

**Submission:** Incomplete residential submission
**Overall status:** FAIL
**Prototype readiness score:** 0/100
**Information completeness:** 0%
**Rule pack:** demo-nl-information-quality-2026 v2.0.0
**Jurisdiction:** Netherlands (demonstration only)
**Submission SHA-256:** `d20101f376c87b2db87562b58fbd908c90ad824cc1b97f6b29adedd37acf90d6`
**Audit chain verified:** True

## Summary

- Services executed: 4
- Checks executed: 28
- Failures: 7
- Warnings: 12

## Service findings

### Geometry and spatial consistency — WARNING
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **GEO-003 — Footprint area missing** (WARNING)
  - Field: `building.footprint_area_m2`
  - Finding: Building footprint area has not been supplied.
  - Recommendation: Add footprint area or derive it from the BIM model.
  - Source: No statutory authority; architecture demonstration only.
- **GEO-007 — Construction year missing** (WARNING)
  - Field: `building.construction_year`
  - Finding: Construction year has not been supplied.
  - Recommendation: Add the construction year or identify the source record.
  - Source: No statutory authority; architecture demonstration only.

### Energy information completeness — FAIL
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **ENE-001 — Wall U-value missing** (FAIL)
  - Field: `building.envelope.wall_u_value_w_m2k`
  - Finding: Wall thermal-transmittance information is missing.
  - Recommendation: Provide the proposed wall U-value and calculation reference.
  - Source: No statutory authority; architecture demonstration only.
- **ENE-002 — Roof U-value missing** (FAIL)
  - Field: `building.envelope.roof_u_value_w_m2k`
  - Finding: Roof thermal-transmittance information is missing.
  - Recommendation: Provide the proposed roof U-value and calculation reference.
  - Source: No statutory authority; architecture demonstration only.
- **ENE-003 — Window U-value missing** (FAIL)
  - Field: `building.envelope.window_u_value_w_m2k`
  - Finding: Window thermal-transmittance information is missing.
  - Recommendation: Provide the proposed window U-value.
  - Source: No statutory authority; architecture demonstration only.
- **ENE-004 — Glazing ratio missing** (WARNING)
  - Field: `building.envelope.glazing_ratio_percent`
  - Finding: The glazing ratio has not been supplied.
  - Recommendation: Add the ratio or derive it from façade geometry.
  - Source: No statutory authority; architecture demonstration only.
- **ENE-005 — Heating-system description missing** (FAIL)
  - Field: `building.energy_systems.heating_system`
  - Finding: Heating-system information is missing.
  - Recommendation: Describe the main heating generation and distribution system.
  - Source: No statutory authority; architecture demonstration only.
- **ENE-006 — Primary-energy indicator missing** (WARNING)
  - Field: `building.energy_systems.estimated_primary_energy_kwh_m2_year`
  - Finding: The estimated primary-energy indicator has not been supplied.
  - Recommendation: Add the calculated indicator and calculation method.
  - Source: No statutory authority; architecture demonstration only.
- **ENE-007 — Ventilation-system description missing** (WARNING)
  - Field: `building.energy_systems.ventilation_system`
  - Finding: Ventilation-system information is missing.
  - Recommendation: Describe the proposed natural or mechanical ventilation system.
  - Source: No statutory authority; architecture demonstration only.

### Fire-safety information completeness — FAIL
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **FIR-001 — Occupancy class missing** (FAIL)
  - Field: `building.fire_safety.occupancy_class`
  - Finding: The fire-safety occupancy classification is missing.
  - Recommendation: Provide the occupancy classification and basis.
  - Source: No statutory authority; architecture demonstration only.
- **FIR-002 — Evacuation routes missing** (FAIL)
  - Field: `building.fire_safety.evacuation_routes`
  - Finding: At least 1 evacuation route must be described.
  - Recommendation: Identify the proposed evacuation routes.
  - Source: No statutory authority; architecture demonstration only.
- **FIR-003 — Fire-compartment information missing** (WARNING)
  - Field: `building.fire_safety.fire_compartments`
  - Finding: Fire-compartment information is missing.
  - Recommendation: Add the number of compartments and drawing references.
  - Source: No statutory authority; architecture demonstration only.
- **FIR-004 — Detection-system information missing** (WARNING)
  - Field: `building.fire_safety.detection_system`
  - Finding: Fire-detection-system information is missing.
  - Recommendation: State whether a detection system is proposed.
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

### Document package and exchange metadata — FAIL
_Service 2.0; rule pack demo-nl-information-quality-2026 v2.0.0._
- **DOC-001 — Document package is empty** (FAIL)
  - Field: `documents`
  - Finding: No submitted documents are registered.
  - Recommendation: Register the BIM model, reports, and drawings.
  - Source: No statutory authority; architecture demonstration only.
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

## Disclaimer

These are illustrative information-quality rules and are not official Dutch building regulations or legal determinations.
