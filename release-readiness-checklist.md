# Release-Readiness Checklist

## Release Candidate

| Item | Value |
| --- | --- |
| Release candidate | RC-001 |
| Project version | v0.1.0 |
| Baseline | Ubuntu 22.04 WSL2, Python 3.10+, ROS2 Humble target |

## Mandatory Criteria

| Criterion | Required State | Status |
| --- | --- | --- |
| Critical defects | 0 open Critical defects | Pending automated check |
| Mandatory tests | All passed | Pending pytest execution |
| System health | Green | Pending generated report |
| Sensor data validity | At least 95 percent valid | Pending generated report |
| Fusion success rate | At least 95 percent fused successfully | Pending dashboard/report check |
| Sensor synchronisation quality | At least 95 percent within timing threshold | Pending dashboard/report check |
| Interface document | Complete | Complete |
| Configuration baseline | Documented | Complete |
| Verification summary | Complete | Pending generated report |
| Release-readiness checklist | Complete | Complete |
| Dashboard evidence view | Runs from fallback CSV files | Pending dashboard run |

## Decision Rules

- Ready: all mandatory criteria are satisfied.
- Not Ready: one or more mandatory criteria are not satisfied.
- Conditional Ready: reserved for future use and requires explicit release-manager rationale.

## Dashboard Gate Mapping

The Streamlit dashboard maps the criteria above to:

- Go: all mandatory criteria pass.
- Go with Risk: no Critical or release-blocking defects exist and tests pass, but one or more readiness items need review.
- No-Go: Critical defects, release-blocking defects, or mandatory test failures exist.

Release is also blocked when fusion success rate, synchronisation quality, sensor health, configuration baseline, or verification summary fail mandatory thresholds.
