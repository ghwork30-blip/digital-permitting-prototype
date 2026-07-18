# Threat Model — Federated Digital Building-Permit Prototype

## Assets

- submitted building and applicant information;
- municipal review records;
- rule packs and effective dates;
- service results and recommendations;
- audit trail and submission hashes;
- identity and authorisation metadata in future implementations.

## Trust boundaries

1. Applicant environment to permitting platform.
2. Platform to independent checking provider.
3. Provider response to result aggregator.
4. Platform persistence layer.
5. Municipal reviewer interface.
6. Rule-pack publisher to rule-pack registry.

## Principal threats

| Threat | Example | Proposed control |
|---|---|---|
| Tampering | Altering a result after service execution | Hash-linked audit chain and signed service responses |
| Spoofing | Impersonating an applicant or provider | Federated identity, mutual TLS, signed tokens |
| Repudiation | Denying that a submission was made | Timestamped receipt, submission digest, immutable audit storage |
| Information disclosure | Exposing applicant or building data | Least-privilege access, encryption, data minimisation |
| Denial of service | Flooding checking providers | Rate limits, queues, circuit breakers |
| Rule manipulation | Using an unauthorised rule pack | Signed versioned packs, provenance, effective dates |
| Semantic mismatch | Different meaning of the same field | Shared ontology, schema versioning, mapping validation |

## Prototype coverage

The prototype implements submission hashing, rule-pack provenance, explicit
service versions, and a hash-linked audit chain. It does not implement real
authentication, encryption, signatures, or secure immutable storage.
