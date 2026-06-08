# Configuration Baseline

## Release Candidate Baseline

| Baseline Item | Value |
| --- | --- |
| OS | Ubuntu 22.04 WSL2 |
| ROS2 version | Humble |
| Python version | 3.10+ |
| Project version | v0.1.0 |
| Message schema | multi_sensor_fusion_v1 |
| Test suite | integration_test_v1 |
| Release candidate | RC-001 |

## Baseline Intent

This baseline defines the expected environment and artefact versions for the first release-readiness assessment. The Python fallback pipeline is the mandatory execution path for `v0.1.0`. ROS2 Humble is the planned integration target after the fallback behaviour is verified.

## Baseline Control Rules

- Any change to the message schema requires an interface-control update.
- Any change to release criteria requires an update to the release-readiness checklist.
- Any change to test scope requires an update to the test plan.
- Release reports must identify the active release candidate.

## Baseline: v0.1.0-python-fallback-baseline

Date: 2026-06-08

Scope:
- Initial Python fallback pipeline
- Simulated Radar, Camera and IMU data structure
- Lightweight sensor fusion pipeline
- Defect log and release-readiness artifacts
- Initial Streamlit dashboard structure, if available
- Documentation structure for future ROS2 integration

Environment:
- Current development environment: Windows local Python
- Planned integration environment: WSL2 Ubuntu 22.04 + ROS2 Humble
- Python version: <your version>
- ROS2 status: Not yet installed / planned for next phase

Release decision:
- Status: Development baseline
- Release tag: v0.1.0
- ROS2 integration: Deferred to v0.2.0 / v0.3.0
