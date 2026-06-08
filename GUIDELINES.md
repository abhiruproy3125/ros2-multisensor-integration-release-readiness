# ROS2 System Integration & Release Readiness Simulator - Guidelines

## 1. Project Purpose

This project demonstrates how a software-intensive autonomous system can be integrated, verified, governed, and assessed for release readiness. The focus is not advanced robotics algorithms. The focus is professional delivery practice: interface definition, configuration baseline control, test evidence, defect governance, system health monitoring, and release decision-making.

The first version is deliberately achievable within one week. It starts with a Python-only fallback pipeline that can run without ROS2, then adds ROS2 nodes after the system behaviour and engineering artefacts are stable.

## 2. Career Positioning

This repository is designed to support the following target identity:

**Technical Project Manager | Software Implementation & Integration | Release Readiness | Configuration & V&V Governance**

It should be useful evidence for roles such as:

- Software Integration Engineer
- Systems Integration Engineer
- V&V Coordinator
- Configuration & Integration Manager
- Technical Project Manager - Autonomous Systems
- Robotics Software Integration Engineer
- Release Manager for software-intensive systems

The project should read like a technical delivery portfolio rather than a coding playground. Every major feature should connect to a requirement, interface, test, defect record, baseline item, or release-readiness criterion.

## 3. System Architecture

The target ROS2 architecture contains the following logical components:

1. `radar_node`
   - Publishes simulated radar object detections.

2. `camera_node`
   - Publishes simulated camera object detections.

3. `imu_node`
   - Publishes simulated motion-state evidence.

4. `sensor_fusion_node`
   - Matches radar, camera, and IMU data by timestamp.
   - Produces a fused object stream.

5. `health_monitor_node`
   - Monitors fusion quality, synchronisation quality, invalid data, and anomalies.
   - Classifies health as Green, Amber, or Red.

6. `release_report_generator`
   - Combines test results, defects, health status, interface status, baseline status, and checklist status.
   - Produces a Markdown release-readiness report.

Initial fallback architecture:

```mermaid
flowchart LR
    A["generate_radar_data.py"] --> D["radar_data.csv"]
    B["generate_camera_data.py"] --> E["camera_data.csv"]
    C["generate_imu_data.py"] --> G["imu_data.csv"]
    D --> H["fuse_sensor_data.py"]
    E --> H
    G --> H
    H --> I["fused_sensor_stream.csv"]
    I --> J["process_fused_stream.py"]
    J --> K["processed_sensor_data.csv"]
    K --> L["generate_release_report.py"]
    L --> M["docs/release-readiness-report.md"]
```

## Multi-Sensor Integration Extension

The project now extends the original single simulated sensor concept into a lightweight multi-sensor autonomous-system integration model. Radar, camera, and IMU streams were introduced because they reflect common integration patterns in autonomous systems without requiring real sensors, deep learning models, CUDA, RViz, Gazebo, or complex perception algorithms.

The extension demonstrates:

- multiple upstream sensor interfaces with different data models;
- timestamp-based data synchronisation;
- basic object-level fusion into a single fused stream;
- confidence scoring across heterogeneous inputs;
- anomaly detection based on confidence, timing, IMU state, and sensor error flags;
- health monitoring based on fusion quality and synchronisation quality;
- release-readiness decisions that include sensor integration evidence.

The current fallback implementation fuses radar, camera, and IMU data. A LiDAR ROS2 package placeholder is included as a future extension point, but LiDAR is intentionally deferred so the first multi-sensor version remains achievable and easy to explain.

Updated architecture:

```mermaid
flowchart LR
    R[Radar Node] --> F[Sensor Fusion Node]
    C[Camera Node] --> F
    I[IMU Node] --> F
    F --> H[Health Monitor Node]
    H --> RR[Release Report Generator]
    RR --> D[Streamlit Dashboard]
```

## 4. Free Tool Stack

The project uses only free and open-source local tooling:

- Windows 10 or 11
- WSL2
- Ubuntu 22.04
- VS Code with Remote WSL
- Python 3.10+
- pytest
- pandas
- Plotly
- Streamlit
- Git and GitHub
- ROS2 Humble, added after the fallback pipeline is stable
- Markdown documentation
- Optional later additions: MkDocs, Docker Compose, Streamlit, Mermaid diagrams

No paid services, cloud dependencies, robotics hardware, RViz, or Gazebo are required for version `v0.1.0`.

## 5. WSL2 Setup Instructions

Recommended baseline:

```bash
wsl --install
```

Install Ubuntu 22.04 from the Microsoft Store, then open Ubuntu and run:

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv git
```

Clone the repository inside the Linux filesystem:

```bash
git clone https://github.com/<your-user>/ros2-integration-release-readiness.git
cd ros2-integration-release-readiness
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Open in VS Code:

```bash
code .
```

ROS2 Humble can be installed later using the official Ubuntu 22.04 instructions. The Python fallback must work before ROS2 work begins.

## 6. Python Fallback Strategy

The fallback pipeline is the first deliverable and must remain usable even when ROS2 is not installed.

Pipeline:

1. Generate sample sensor data.
2. Process and validate the data.
3. Evaluate health and release readiness.
4. Generate a Markdown release-readiness report.
5. Run pytest checks for data quality and gate logic.

Commands:

```bash
python scripts/generate_sensor_data.py
python scripts/process_sensor_data.py
python scripts/generate_release_report.py
pytest
```

The fallback pipeline becomes the reference implementation for later ROS2 node behaviour.

## 7. Dashboard Strategy

The Streamlit dashboard is the release-readiness front end for the fallback pipeline. It must work before ROS2 is installed and read the CSV and Markdown evidence produced by the Python scripts.

Dashboard responsibilities:

- Convert technical outputs into management-ready release status.
- Visualise sensor validity, latency, defects, and test evidence.
- Show configuration baseline completeness.
- Apply release gate logic consistently with the scripts and tests.
- Generate `reports/release_readiness_report.md`.

The dashboard is intentionally evidence-driven. It should not hide weak results. If defects, failed tests, missing evidence, or poor health exist, the dashboard should show them clearly as release risk.

## 8. ROS2 Implementation Strategy

ROS2 should be added after the fallback pipeline is stable.

Recommended approach:

1. Create `ros2_ws/src` packages for each logical component.
2. Use Python ROS2 packages first.
3. Reuse validation and release-gate rules from the fallback scripts and dashboard utilities where practical.
4. Define a simple message schema equivalent to `sensor_msg_v1`.
5. Write ROS2 node outputs to the same CSV files or compatible report inputs.
6. Add launch files only after individual nodes work.
7. Keep the ROS2 path optional for `v0.1.0` to protect the one-week delivery goal.

The ROS2 implementation should not introduce Gazebo, RViz, hardware drivers, or complex robotics algorithms in the first release.

## 9. Data Model

### `sample_sensor_data.csv`

| Field | Meaning |
| --- | --- |
| `timestamp` | ISO-8601 timestamp for the simulated message |
| `sensor_id` | Identifier for the simulated sensor |
| `position_x` | Simulated x position |
| `position_y` | Simulated y position |
| `velocity` | Simulated velocity |
| `signal_quality` | Signal quality from 0.0 to 1.0 |
| `error_flag` | Boolean-like flag indicating an error condition |

### `processed_sensor_data.csv`

| Field | Meaning |
| --- | --- |
| `timestamp` | Source message timestamp |
| `sensor_id` | Source sensor identifier |
| `valid_message` | Whether the message passed validation |
| `latency_ms` | Gap from previous message for the same sensor |
| `derived_status` | Green, Amber, or Red status for the message |
| `anomaly_detected` | Whether validation or latency rules found an anomaly |

### `defect_log.csv`

| Field | Meaning |
| --- | --- |
| `defect_id` | Unique defect identifier |
| `title` | Short defect title |
| `severity` | Critical, High, Medium, or Low |
| `status` | Open, In Progress, Resolved, Verified, or Closed |
| `owner` | Defect owner |
| `linked_requirement` | Requirement traced to the defect |
| `release_blocker` | Whether the defect blocks release |
| `notes` | Short evidence or decision note |

### `test_results.csv`

| Field | Meaning |
| --- | --- |
| `test_id` | Unique test identifier |
| `test_name` | Name of the test |
| `linked_requirement` | Requirement verified by the test |
| `result` | Pass, Fail, or Blocked |
| `evidence` | Evidence file or command |
| `date` | Test execution date |

## 10. Functional Requirements

| ID | Requirement |
| --- | --- |
| FR-001 | The system shall generate simulated sensor messages. |
| FR-002 | The system shall validate incoming sensor data. |
| FR-003 | The system shall detect invalid values. |
| FR-004 | The system shall detect missing or delayed messages. |
| FR-005 | The system shall classify system health as Green, Amber, or Red. |
| FR-006 | The system shall maintain a defect log. |
| FR-007 | The system shall define a configuration baseline. |
| FR-008 | The system shall generate a Markdown release-readiness report. |
| FR-009 | The system shall block release readiness if critical defects are open. |
| FR-010 | The system shall include tests that validate data quality and release-readiness logic. |

## 11. Non-Functional Requirements

| ID | Requirement |
| --- | --- |
| NFR-001 | The project shall run locally without paid tools. |
| NFR-002 | The Python fallback shall run without ROS2. |
| NFR-003 | Documentation shall be readable directly on GitHub. |
| NFR-004 | Tests shall be runnable with pytest. |
| NFR-005 | GitHub Actions shall validate the project. |
| NFR-006 | The project shall be understandable to non-robotics recruiters as a systems integration and release-readiness portfolio project. |
| NFR-007 | The project shall avoid unnecessary GUI dependencies. |

## 12. Interface Design

The first interface baseline is `sensor_msg_v1`, represented as a CSV schema and later mapped to a ROS2 message or ROS2 topic payload.

Interface control rules:

- Field names must remain stable within a release candidate.
- Units and ranges must be documented.
- Any schema change requires an update to the interface-control document.
- Processing and tests must fail clearly when mandatory fields are missing.
- Future ROS2 topics should preserve the same logical fields.

## 13. Defect Governance Model

Defect states:

```text
Open -> In Progress -> Resolved -> Verified -> Closed
```

Severity model:

- Critical: blocks release.
- High: major integration issue.
- Medium: workaround exists.
- Low: minor issue or documentation improvement.

Release impact:

- Any open Critical defect blocks release readiness.
- High defects require explicit release-manager review.
- Medium and Low defects may be deferred with documented rationale.

## 14. Configuration Baseline Model

The `v0.1.0` baseline is:

- OS: Ubuntu 22.04 WSL2
- ROS2 version: Humble
- Python version: 3.10+
- Project version: v0.1.0
- Message schema: sensor_msg_v1
- Test suite: integration_test_v1
- Release candidate: RC-001

Any release-readiness decision must reference the active baseline so the evidence is reproducible.

## 15. Verification and Validation Strategy

Verification asks: did we build the system correctly?

- Unit tests validate data ranges and gate logic.
- Integration tests validate the fallback pipeline from CSV input to report output.
- Documentation checks confirm that required engineering artefacts exist.

Validation asks: did we build the right demonstration?

- The repository must communicate systems integration competence.
- The report must show release-governance thinking.
- The project must be understandable to engineering managers and recruiters.

Traceability model:

```text
Requirement -> Test -> Evidence -> Release criterion
```

## 16. Release-Readiness Criteria

A release can be marked ready only if:

- Critical defects = 0
- All mandatory tests passed
- System health = Green
- Sensor data validity threshold passed
- Interface document complete
- Configuration baseline documented
- Verification summary complete
- Release-readiness checklist complete

Initial recommended threshold:

- Sensor validity rate must be at least 95 percent.
- No delayed message gap may exceed 500 ms for Green health.

## 17. GitHub Actions Quality Checks

The initial CI workflow should:

1. Check out the repository.
2. Install Python 3.10 or newer.
3. Install `requirements.txt`.
4. Run the fallback pipeline.
5. Run `pytest`.
6. Optionally upload or retain generated report artefacts.

This will be added after the initial scripts and tests are stable.

## 18. Documentation Plan

Top-level documents:

- `README.md`: project summary, quick start, portfolio value.
- `GUIDELINES.md`: full execution plan.
- `architecture.md`: target architecture and component responsibilities.
- `integration-plan.md`: integration sequencing and evidence.
- `test-plan.md`: test scope, methods, and traceability.
- `configuration-baseline.md`: reproducibility baseline.
- `release-readiness-checklist.md`: release gate.
- `defect-log.md`: human-readable defect governance.
- `interface-control-document.md`: schema and interface rules.
- `verification-summary.md`: verification status and evidence commands.
- `dashboard/README.md`: dashboard usage and evidence inputs.

`docs/` documents:

- `system-context.md`: system boundary and stakeholders.
- `requirements.md`: requirements catalogue.
- `integration-test-results.md`: test evidence summary.
- `release-readiness-report.md`: generated or curated release evidence.
- `lessons-learned.md`: reflective portfolio learning.

## 19. One-Week Execution Roadmap

Day 1:

- Create repository structure.
- Create `GUIDELINES.md`, `README.md`, context, requirements, baseline, ICD, checklist, defect log, and test plan.

Day 2:

- Implement Python data generation and processing.
- Generate sample CSV data.
- Document data model.

Day 3:

- Implement release report generator.
- Add release gate logic.
- Create default defect and test-result CSV evidence.
- Add Streamlit dashboard utilities and first dashboard view.

Day 4:

- Add pytest coverage for data validity, health classification, and release gating.
- Add pytest coverage for dashboard data loading and scoring.
- Add GitHub Actions.

Day 5:

- Add initial ROS2 workspace structure and Python ROS2 package skeletons.
- Map fallback logic to ROS2 node responsibilities.

Day 6:

- Polish documentation.
- Add diagrams, issue templates, risk register, and decision log if time allows.

Day 7:

- Run final verification.
- Produce release-readiness report.
- Prepare LinkedIn/CV portfolio description and screenshots.

## 20. Daily Deliverables

| Day | Deliverable |
| --- | --- |
| 1 | Repository skeleton and core engineering documents |
| 2 | Working Python data generation and processing |
| 3 | Markdown release report generation and dashboard foundation |
| 4 | Passing pytest suite, dashboard tests, and CI workflow |
| 5 | ROS2 package skeleton and topic/interface plan |
| 6 | Documentation polish and optional governance artefacts |
| 7 | Final release candidate evidence pack |

## 21. Definition of Done

The first release is done when:

- The Python fallback pipeline runs from start to finish.
- `pytest` passes locally.
- The generated release-readiness report explains the release decision.
- The dashboard runs from fallback CSV evidence without ROS2.
- Core engineering documents are present and internally consistent.
- Requirements are traced to tests or planned verification evidence.
- The configuration baseline is documented.
- The defect governance model is documented.
- The repository can be understood directly from GitHub.

## 22. Nice-to-Have Additions

- MkDocs documentation site
- Mermaid architecture diagram
- Docker Compose file
- GitHub Actions badge
- Sample release-readiness dashboard
- Simple Streamlit or CLI report viewer
- German summary page `README_DE.md`
- AI-assisted workflow log explaining responsible AI use
- LinkedIn portfolio post draft
- Project screenshots
- Demo GIF
- Issue templates for bugs and release readiness
- Pull request template
- `CHANGELOG.md`
- `decision-log.md`
- `risk-register.md`

## 23. Interview Talking Points

- "I built the project to demonstrate integration and release governance, not just algorithm development."
- "The Python fallback reduced delivery risk before adding ROS2 complexity."
- "Each feature is connected to a requirement, test, defect, interface, baseline, or release criterion."
- "The release gate blocks readiness when critical defects are open or mandatory evidence is missing."
- "The system uses Green, Amber, and Red health classification to support release decision-making."
- "I treated documentation as part of the engineered system, not as an afterthought."

## 24. CV/LinkedIn Project Description

**ROS2 System Integration & Release Readiness Simulator**  
Built a local, open-source portfolio project demonstrating software/system integration, verification governance, configuration baseline management, defect tracking, and release-readiness decision-making for a simulated ROS2-based autonomous system. Implemented a Python fallback pipeline for sensor-data generation, validation, health classification, test evidence, and Markdown release reporting, with a planned ROS2 Humble implementation for node-based integration. Designed the repository as a professional delivery artefact for software integration, V&V, configuration management, and release-management roles.
