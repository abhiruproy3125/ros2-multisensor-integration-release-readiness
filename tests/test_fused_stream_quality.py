from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from fuse_sensor_data import fuse_sensor_rows  # noqa: E402
from generate_camera_data import generate_camera_rows  # noqa: E402
from generate_imu_data import generate_imu_rows  # noqa: E402
from generate_radar_data import generate_radar_rows  # noqa: E402
from process_fused_stream import process_fused_rows  # noqa: E402


def test_clean_fused_stream_processes_as_green_valid_messages():
    fused_rows = fuse_sensor_rows(
        generate_radar_rows(count=5),
        generate_camera_rows(count=5),
        generate_imu_rows(count=5),
    )

    processed_rows = process_fused_rows(fused_rows)

    assert all(row["valid_message"] == "true" for row in processed_rows)
    assert all(row["derived_status"] == "Green" for row in processed_rows)


def test_low_confidence_fusion_is_marked_as_anomaly_and_red():
    radar_rows = generate_radar_rows(count=5, include_anomalies=True)
    camera_rows = generate_camera_rows(count=5)
    imu_rows = generate_imu_rows(count=5)

    fused_rows = fuse_sensor_rows(radar_rows, camera_rows, imu_rows)
    processed_rows = process_fused_rows(fused_rows)

    assert any(row["anomaly_detected"] == "true" for row in fused_rows)
    assert any(row["derived_status"] == "Red" for row in processed_rows)

