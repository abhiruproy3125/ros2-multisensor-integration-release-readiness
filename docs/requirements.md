# Requirements

## Functional Requirements

| ID | Requirement | Verification Method |
| --- | --- | --- |
| FR-001 | The system shall generate simulated sensor messages. | Script execution and generated CSV inspection |
| FR-002 | The system shall validate incoming sensor data. | Unit test and processed output |
| FR-003 | The system shall detect invalid values. | Unit test with invalid sample data |
| FR-004 | The system shall detect missing or delayed messages. | Unit test and latency threshold check |
| FR-005 | The system shall classify system health as Green, Amber, or Red. | Unit test and report evidence |
| FR-006 | The system shall maintain a defect log. | Defect log review and report input |
| FR-007 | The system shall define a configuration baseline. | Baseline document review |
| FR-008 | The system shall generate a Markdown release-readiness report. | Script execution and report review |
| FR-009 | The system shall block release readiness if critical defects are open. | Unit test of release gate |
| FR-010 | The system shall include tests that validate data quality and release-readiness logic. | pytest execution |
| FR-011 | The system shall simulate radar sensor data. | `tests/test_radar_data_validity.py` |
| FR-012 | The system shall simulate camera detection data. | `tests/test_camera_data_validity.py` |
| FR-013 | The system shall simulate IMU motion data. | `tests/test_imu_data_validity.py` |
| FR-014 | The system shall fuse radar, camera and IMU data into one fused object stream. | `tests/test_sensor_fusion_logic.py` |
| FR-015 | The system shall detect synchronisation mismatches between sensor streams. | `tests/test_sensor_fusion_logic.py` |
| FR-016 | The system shall calculate fusion confidence. | `tests/test_sensor_fusion_logic.py` |
| FR-017 | The system shall flag fusion anomalies. | `tests/test_fused_stream_quality.py` |
| FR-018 | The dashboard shall visualise sensor health, fusion quality and fused stream readiness. | Dashboard execution and dashboard tests |

## Non-Functional Requirements

| ID | Requirement | Verification Method |
| --- | --- | --- |
| NFR-001 | The project shall run locally without paid tools. | Local execution |
| NFR-002 | The Python fallback shall run without ROS2. | Local execution without ROS2 dependency |
| NFR-003 | Documentation shall be readable directly on GitHub. | Markdown review |
| NFR-004 | Tests shall be runnable with pytest. | pytest execution |
| NFR-005 | GitHub Actions shall validate the project. | CI workflow execution, planned for next step |
| NFR-006 | The project shall be understandable to non-robotics recruiters as a systems integration and release-readiness portfolio project. | README and documentation review |
| NFR-007 | The project shall avoid unnecessary GUI dependencies. | Dependency review |
| NFR-008 | The fusion logic shall remain explainable and lightweight. | Fusion logic document and code review |
| NFR-009 | The project shall avoid deep learning, CUDA and real sensor dependencies. | Dependency and architecture review |
| NFR-010 | The dashboard shall make sensor integration quality understandable to both technical and non-technical reviewers. | Dashboard review |

## Traceability Approach

Each requirement should connect to at least one of:

- Python fallback script
- Test case
- Defect record
- Interface definition
- Baseline item
- Release-readiness criterion
