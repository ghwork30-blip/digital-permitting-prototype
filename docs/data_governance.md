# Data Governance and Federated Responsibility

## Data ownership

The applicant remains responsible for source information. Specialist providers
are responsible for their result statements. The municipality remains
responsible for the administrative decision.

## Minimum provenance

Every evaluation should preserve:

- project and submission identifier;
- submission schema version;
- submission hash;
- rule-pack identifier and version;
- service provider and service version;
- execution timestamp;
- finding code and affected data path;
- recommendation and source reference.

## Versioning policy

A changed schema, rule pack, or service should produce a new version. Previous
evaluations must remain reproducible against the versions used at the time.

## Retention and minimisation

Only information needed for the permitting purpose should be retained.
Personally identifiable information requires explicit access controls and
retention rules in a production implementation.
