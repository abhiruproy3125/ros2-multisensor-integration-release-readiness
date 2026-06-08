# ROS2 System Integration & Release Readiness Simulator

This repository is a technical delivery portfolio project for a simulated ROS2-based autonomous system. It demonstrates software and systems integration practice: interface control, verification evidence, configuration baseline management, defect governance, health monitoring, and release-readiness decision-making.

The goal is not to build a complex robotics algorithm. The goal is to show how a software-intensive system can be prepared, tested, governed, and assessed for release.

## Career Focus

Target identity:

**Technical Project Manager | Software Implementation & Integration | Release Readiness | Configuration & V&V Governance**

Relevant role families:

- Software Integration Engineer
- Systems Integration Engineer
- V&V Coordinator
- Configuration & Integration Manager
- Technical Project Manager - Autonomous Systems
- Robotics Software Integration Engineer
- Release Manager for software-intensive systems

## Current Scope

Version `v0.1.0` starts with a Python-only fallback pipeline that works without ROS2:

1. Generate simulated radar, camera, and IMU data.
2. Fuse the sensor streams into one fused object stream.
3. Process the fused stream into health-monitor evidence.
4. Evaluate release-readiness gates.
5. Generate a Markdown release-readiness report.
6. Run pytest checks for data quality, fusion logic, synchronisation, and release-gate logic.

The project also includes a Streamlit dashboard that turns fallback evidence into a management-ready release-readiness view.

ROS2 Humble nodes will be added after the fallback behaviour and engineering artefacts are stable.

## Quick Start

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the fallback pipeline:

```bash
python scripts/generate_radar_data.py
python scripts/generate_camera_data.py
python scripts/generate_imu_data.py
python scripts/fuse_sensor_data.py
python scripts/process_fused_stream.py
python scripts/generate_release_report.py
```

Run tests:

```bash
pytest
```

Run the dashboard:

```bash
streamlit run dashboard/app.py
```

## Main Artefacts

- `GUIDELINES.md`: full execution roadmap and engineering approach.
- `docs/requirements.md`: functional and non-functional requirements.
- `interface-control-document.md`: controlled interface and data schema.
- `configuration-baseline.md`: reproducible baseline for the release candidate.
- `release-readiness-checklist.md`: release gate criteria.
- `defect-log.md`: defect states, severities, and starter log.
- `test-plan.md`: verification strategy and test cases.
- `docs/release-readiness-report.md`: generated release-readiness report.
- `docs/sensor-interface-control-document.md`: radar, camera, IMU, and fused-stream interfaces.
- `docs/fusion-logic.md`: simple explainable fusion rules.
- `docs/data-synchronisation-strategy.md`: timestamp matching and synchronisation release impact.
- `dashboard/`: Streamlit release-readiness dashboard.
- `verification-summary.md`: verification evidence summary.

## System Components

Target ROS2 components:

- `radar_node`
- `camera_node`
- `imu_node`
- `lidar_node`, reserved future extension
- `sensor_fusion_node`
- `health_monitor_node`
- `release_report_generator`

Python fallback scripts:

- `scripts/generate_radar_data.py`
- `scripts/generate_camera_data.py`
- `scripts/generate_imu_data.py`
- `scripts/fuse_sensor_data.py`
- `scripts/process_fused_stream.py`
- `scripts/generate_release_report.py`

## Multi-Sensor Architecture

```mermaid
flowchart LR
    R[Radar Node] --> F[Sensor Fusion Node]
    C[Camera Node] --> F
    I[IMU Node] --> F
    F --> H[Health Monitor Node]
    H --> RR[Release Report Generator]
    RR --> D[Streamlit Dashboard]
```

Dashboard modules:

- `dashboard/app.py`
- `dashboard/utils/data_loader.py`
- `dashboard/utils/scoring.py`
- `dashboard/components/`

## Streamlit Dashboard

The dashboard reads the same CSV and Markdown evidence used by the fallback pipeline:

- `data/sample_sensor_data.csv`
- `data/radar_data.csv`
- `data/camera_data.csv`
- `data/imu_data.csv`
- `data/fused_sensor_stream.csv`
- `data/processed_sensor_data.csv`
- `data/test_results.csv`
- `data/defect_log.csv`
- `configuration-baseline.md`
- `release-readiness-checklist.md`
- `verification-summary.md`

It provides tabs for executive overview, multi-sensor overview, sensor health, fusion quality, fused object stream, defect governance, verification evidence, configuration baseline, release gate status, and generated release reports.

Recommended screenshots to add later:

- Executive Overview with the Go / Go with Risk / No-Go decision visible.
- Multi-Sensor Overview showing radar, camera, IMU, and fused object counts.
- Fusion Quality showing fusion success rate, confidence, synchronisation quality, and anomalies.
- Defect Governance showing severity and status charts.
- Release Readiness Gate showing pass/fail criteria.

## Release Gate

A release can be marked ready only if:

- Critical defects = 0
- All mandatory tests passed
- System health = Green
- Sensor data validity threshold passed
- Interface document complete
- Configuration baseline documented
- Verification summary complete
- Release-readiness checklist complete

## Recommended Environment

- Windows with WSL2
- Ubuntu 22.04
- VS Code Remote WSL
- Python 3.10+
- ROS2 Humble, optional after fallback completion

No paid tools, hardware, RViz, or Gazebo are required.
