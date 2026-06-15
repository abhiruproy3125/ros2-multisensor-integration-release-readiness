# Defect Log

## Governance Model

Defect states:

```text
Open -> In Progress -> Resolved -> Verified -> Closed
```

Defect severity:

- Critical: blocks release.
- High: major integration issue.
- Medium: workaround exists.
- Low: minor issue or documentation improvement.

## Starter Defect Register

| Defect ID | Title | Severity | Status | Owner | Linked Requirement | Release Blocker | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEF-001 | Initial documentation review before first tagged release | Low | Open | Project owner | NFR-003 | No | Planned documentation polish item |

## Release Impact Rules

- Any open Critical defect blocks release readiness.
- High defects require release-manager review.
- Medium and Low defects may be deferred if the rationale is documented.
- Resolved defects require verification before closure.

