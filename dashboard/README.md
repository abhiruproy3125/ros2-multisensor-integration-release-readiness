# Streamlit Dashboard

This dashboard visualises the Python fallback evidence for the ROS2 System Integration & Release Readiness Simulator. It is designed as a recruiter-friendly and engineering-manager-friendly front end for multi-sensor integration health, fusion quality, verification evidence, defect governance, configuration baseline status, and release-readiness decisions.

It does not require ROS2. Later ROS2 nodes can write to the same CSV files and reports folder, allowing the dashboard to become the release-readiness front end for the full ROS2 implementation.

## Run

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Evidence Inputs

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

## Sections

- Executive Overview
- Multi-Sensor Overview
- Sensor Health
- Fusion Quality
- Fused Object Stream
- Defect Governance
- Verification Evidence
- Configuration Baseline
- Release Readiness Gate
- Auto-generated Release Report

## Report Output

The dashboard can generate:

```text
reports/release_readiness_report.md
```
