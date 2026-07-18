# Technological Design Portfolio  
## Federated Digital Building-Permit Architecture Prototype

**Candidate:** Ghazaleh Ghanbari  
**Target programme:** EngD — Reference Architecture for Interoperable and Federated Digital Building Permitting

---

## Page 1 — Problem, stakeholders and requirements

### Problem definition

Digital building permitting involves heterogeneous information produced by applicants, BIM tools, technical specialists, compliance services and public authorities. The challenge is not only to automate individual checks, but to define a common information structure and an architecture that enables independent organisations to exchange and interpret results consistently.

### Stakeholders

- Applicant or designer
- Municipal permitting authority
- Geometry compliance provider
- Energy-information compliance provider
- Fire-safety information provider
- Regulatory-data owner
- Platform operator
- Auditor or reviewer

### Functional requirements

1. Accept a structured permit submission.
2. Validate the common information model.
3. Route requested checks to independent services.
4. Return standardised findings.
5. Aggregate findings into one municipal report.
6. Preserve traceability through project IDs, service names and finding codes.
7. Provide complete, incomplete and inconsistent example scenarios.

### Quality requirements

- **Interoperability:** common JSON structure and standardised result format.
- **Modularity:** services can be added or removed through a registry.
- **Extensibility:** new domains can use the same interface.
- **Traceability:** every result includes a code, field and service.
- **Auditability:** consolidated reports include timestamps and project IDs.
- **Transparency:** validation logic is visible and documented.
- **Security and ownership:** identified as future architectural concerns.
- **Semantic consistency:** demonstrated through a small RDF/SHACL example.

![System context](../diagrams/system_context.svg)

---

## Page 2 — Architecture, implementation and evaluation

### Component architecture

![Component architecture](../diagrams/component_architecture.svg)

### Information model

The prototype defines applicant, location, building, envelope, energy-system, fire-safety, document and requested-service entities using Pydantic. Cross-field validation checks that conditioned floor area does not exceed gross floor area.

### Evaluation scenarios

- **Complete:** all requested services return pass.
- **Incomplete:** missing energy and fire-safety information produces fail findings.
- **Inconsistent:** unusual geometry and limited evacuation information produce warnings.

### Prototype outputs

- Submission validation errors
- Service-level findings
- Consolidated status
- Findings count
- Downloadable JSON report
- Explicit research-use disclaimer

### Limitations

- Rules are illustrative and are not official Dutch regulations.
- No real IFC parsing is included.
- Authentication, identity federation, legal rule versioning and secure audit storage are not implemented.
- Ontology and SHACL files are introductory demonstrations.

### Future development

- IFC extraction and mapping to the common model
- FastAPI service interfaces and OpenAPI contracts
- Formal rule provenance and versioning
- Federated identity and authorisation
- Municipal workflow states and human review
- Knowledge-graph integration
- ArchiMate-based enterprise architecture model
