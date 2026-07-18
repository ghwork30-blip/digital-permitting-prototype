# User-Interface Design

## Design objective

The interface is intended for two audiences:

1. a non-technical reviewer who needs a clear permit-readiness summary;
2. a technical evaluator who wants architecture, provenance, interoperability,
   and audit evidence.

The redesigned interface separates these needs instead of showing all
capabilities on the landing page.

## Main workflow

The first page uses three steps:

1. select an example or upload a submission;
2. confirm a human-readable project summary;
3. run the review and act on prioritised recommendations.

Raw JSON, rule definitions, hashes, IFC text, API commands, and governance
documents are not shown by default.

## Information hierarchy

### Primary information

- project identity;
- overall review status;
- completeness and readiness;
- prioritised action items;
- downloadable report.

### Secondary information

- provider-level findings;
- rule-pack identity;
- audit-chain verification;
- submission fingerprint.

### Advanced information

- raw JSON;
- JSON Schema;
- rule catalogue;
- IFC adapter;
- local history;
- architecture diagrams;
- API and CLI;
- governance and security documents.

## Usability choices

- three top-level tabs instead of eight;
- plain-language status labels;
- action-oriented recommendation table;
- provider details collapsed by default;
- technical metadata placed in expanders;
- minimal sidebar with examples, upload, and optional settings;
- responsive card layout;
- visible but unobtrusive regulatory disclaimer.
