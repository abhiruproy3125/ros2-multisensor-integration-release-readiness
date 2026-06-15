# Test Plan

## Scope

This test plan covers the Python fallback pipeline for release candidate `RC-001`. ROS2-specific tests will be added after the fallback pipeline is stable.

## Test Objectives

- Confirm simulated sensor data can be generated.
- Confirm radar, camera, and IMU data can be generated.
- Confirm sensor data validation detects invalid values.
- Confirm delayed or missing message patterns affect health classification.
- Confirm fusion matching uses nearest timestamps within the configured window.
- Confirm fusion confidence uses the documented weighted calculation.
- Confirm fusion anomalies are flagged for low confidence, timing mismatch, unstable IMU, or sensor error flags.
- Confirm release readiness is blocked by open Critical defects.
- Confirm release readiness requires passed mandatory tests, Green health, acceptable fusion success rate, and acceptable synchronisation quality.

## Test Levels

| Level | Scope |
| --- | --- |
| Unit | Data validation and release-gate functions |
| Integration | Generate, process, and report pipeline |
| Documentation review | Baseline, ICD, checklist, and requirements completeness |

## Initial Test Cases

| Test ID | Test Name | Linked Requirement | Expected Evidence |
| --- | --- | --- | --- |
| TC-001 | Generated sensor data contains mandatory fields | FR-001 | pytest result |
| TC-002 | Invalid sensor values are rejected | FR-002, FR-003 | pytest result |
| TC-003 | Delayed messages are marked as anomalies | FR-004, FR-005 | pytest result |
| TC-004 | Release gate blocks open Critical defects | FR-006, FR-009 | pytest result |
| TC-005 | Release gate passes when all mandatory criteria are met | FR-008, FR-010 | pytest result |
| TC-006 | Radar data validity | FR-011 | pytest result |
| TC-007 | Camera data validity | FR-012 | pytest result |
| TC-008 | IMU data validity | FR-013 | pytest result |
| TC-009 | Sensor fusion matching logic | FR-014, FR-015 | pytest result |
| TC-010 | Fusion confidence calculation | FR-016 | pytest result |
| TC-011 | Fusion anomaly detection | FR-017 | pytest result |
| TC-012 | Dashboard multi-sensor metrics | FR-018, NFR-010 | pytest result |

## Entry Criteria

- Python 3.10+ is available.
- Dependencies from `requirements.txt` are installed.
- Fallback scripts are present.

## Exit Criteria

- `pytest` passes.
- Fallback pipeline runs end to end.
- Generated release report contains a clear Ready or Not Ready decision.
