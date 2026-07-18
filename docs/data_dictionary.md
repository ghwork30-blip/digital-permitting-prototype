# Common Information Model — Data Dictionary

## Submission

| Field | Type | Purpose |
|---|---|---|
| `schema_version` | string | Version of the common submission model |
| `project_id` | string | Stable project identifier |
| `submission_title` | string | Human-readable submission name |
| `submitted_at` | date-time | Optional submission timestamp |
| `requested_checks` | list | Services requested by the applicant or authority |

## Applicant and location

The applicant object records organisation, contact name and email. The location
object records municipality, address, postal code, optional parcel identifier
and optional coordinates.

## Building

The building object records use, floor areas, footprint, height, storeys,
construction year, envelope, energy systems and fire-safety information.

## Documents

Every document has a name, exchange format, reference, version and optional
issuer. References must be unique.

## Standardised findings

Every finding contains:

- stable rule code;
- title;
- severity;
- human-readable message;
- affected data path;
- recommendation;
- explicit `illustrative` rule type.
