"""Load fallback pipeline evidence for the Streamlit dashboard."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"

SAMPLE_SENSOR_COLUMNS = [
    "timestamp",
    "sensor_id",
    "position_x",
    "position_y",
    "velocity",
    "signal_quality",
    "error_flag",
]
PROCESSED_SENSOR_COLUMNS = [
    "timestamp",
    "sensor_id",
    "valid_message",
    "latency_ms",
    "derived_status",
    "anomaly_detected",
]
RADAR_COLUMNS = [
    "timestamp",
    "radar_object_id",
    "range_m",
    "relative_velocity_mps",
    "azimuth_deg",
    "radar_confidence",
    "error_flag",
]
CAMERA_COLUMNS = [
    "timestamp",
    "camera_object_id",
    "object_class",
    "bbox_x",
    "bbox_y",
    "bbox_width",
    "bbox_height",
    "camera_confidence",
    "error_flag",
]
IMU_COLUMNS = [
    "timestamp",
    "acceleration_x",
    "acceleration_y",
    "acceleration_z",
    "gyro_x",
    "gyro_y",
    "gyro_z",
    "imu_status",
    "error_flag",
]
FUSED_COLUMNS = [
    "timestamp",
    "fused_object_id",
    "source_radar_id",
    "source_camera_id",
    "object_class",
    "estimated_distance_m",
    "estimated_relative_velocity_mps",
    "azimuth_deg",
    "fusion_confidence",
    "imu_motion_state",
    "fusion_status",
    "anomaly_detected",
    "sync_delta_ms",
]
TEST_RESULT_COLUMNS = ["test_id", "test_name", "linked_requirement", "result", "evidence", "date"]
DEFECT_COLUMNS = [
    "defect_id",
    "title",
    "severity",
    "status",
    "owner",
    "linked_requirement",
    "release_blocker",
    "notes",
]


@dataclass(frozen=True)
class ProjectData:
    sample_sensor: pd.DataFrame
    processed_sensor: pd.DataFrame
    radar: pd.DataFrame
    camera: pd.DataFrame
    imu: pd.DataFrame
    fused_stream: pd.DataFrame
    test_results: pd.DataFrame
    defects: pd.DataFrame
    configuration_baseline: dict[str, str]
    checklist_text: str
    missing_files: list[str]


def load_csv_or_empty(path: Path, columns: list[str]) -> pd.DataFrame:
    """Read a CSV file, returning a typed empty frame when evidence is missing."""

    if not path.exists():
        return pd.DataFrame(columns=columns)
    return pd.read_csv(path)


def parse_markdown_key_value_table(path: Path) -> dict[str, str]:
    """Parse simple two-column Markdown tables used by project governance docs."""

    if not path.exists():
        return {}

    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|") or "---" in stripped:
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) < 2 or cells[0].lower() in {"item", "baseline item", "criterion"}:
            continue
        values[cells[0]] = cells[1]
    return values


def read_text_or_empty(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def load_project_data(project_root: Path = PROJECT_ROOT) -> ProjectData:
    data_dir = project_root / "data"
    file_map = {
        "sample_sensor_data.csv": data_dir / "sample_sensor_data.csv",
        "radar_data.csv": data_dir / "radar_data.csv",
        "camera_data.csv": data_dir / "camera_data.csv",
        "imu_data.csv": data_dir / "imu_data.csv",
        "fused_sensor_stream.csv": data_dir / "fused_sensor_stream.csv",
        "processed_sensor_data.csv": data_dir / "processed_sensor_data.csv",
        "test_results.csv": data_dir / "test_results.csv",
        "defect_log.csv": data_dir / "defect_log.csv",
        "configuration-baseline.md": project_root / "configuration-baseline.md",
        "release-readiness-checklist.md": project_root / "release-readiness-checklist.md",
    }
    required_names = [
        "radar_data.csv",
        "camera_data.csv",
        "imu_data.csv",
        "fused_sensor_stream.csv",
        "processed_sensor_data.csv",
        "test_results.csv",
        "defect_log.csv",
        "configuration-baseline.md",
        "release-readiness-checklist.md",
    ]
    missing_files = [name for name in required_names if not file_map[name].exists()]

    return ProjectData(
        sample_sensor=load_csv_or_empty(file_map["sample_sensor_data.csv"], SAMPLE_SENSOR_COLUMNS),
        processed_sensor=load_csv_or_empty(file_map["processed_sensor_data.csv"], PROCESSED_SENSOR_COLUMNS),
        radar=load_csv_or_empty(file_map["radar_data.csv"], RADAR_COLUMNS),
        camera=load_csv_or_empty(file_map["camera_data.csv"], CAMERA_COLUMNS),
        imu=load_csv_or_empty(file_map["imu_data.csv"], IMU_COLUMNS),
        fused_stream=load_csv_or_empty(file_map["fused_sensor_stream.csv"], FUSED_COLUMNS),
        test_results=load_csv_or_empty(file_map["test_results.csv"], TEST_RESULT_COLUMNS),
        defects=load_csv_or_empty(file_map["defect_log.csv"], DEFECT_COLUMNS),
        configuration_baseline=parse_markdown_key_value_table(file_map["configuration-baseline.md"]),
        checklist_text=read_text_or_empty(file_map["release-readiness-checklist.md"]),
        missing_files=missing_files,
    )
