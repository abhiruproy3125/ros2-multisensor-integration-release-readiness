from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from fuse_sensor_data import calculate_fusion_confidence, fuse_sensor_rows  # noqa: E402
from generate_camera_data import generate_camera_rows  # noqa: E402
from generate_imu_data import generate_imu_rows  # noqa: E402
from generate_radar_data import generate_radar_rows  # noqa: E402


def test_fusion_matches_nearest_timestamp_and_preserves_source_fields():
    radar_rows = generate_radar_rows(count=3)
    camera_rows = generate_camera_rows(count=3)
    imu_rows = generate_imu_rows(count=3)

    fused_rows = fuse_sensor_rows(radar_rows, camera_rows, imu_rows)

    assert len(fused_rows) == 3
    assert fused_rows[0]["source_radar_id"] == radar_rows[0]["radar_object_id"]
    assert fused_rows[0]["source_camera_id"] == camera_rows[0]["camera_object_id"]
    assert fused_rows[0]["object_class"] == camera_rows[0]["object_class"]
    assert fused_rows[0]["estimated_distance_m"] == radar_rows[0]["range_m"]


def test_fusion_confidence_uses_weighted_average():
    confidence = calculate_fusion_confidence(0.9, 0.8, "turning")

    assert confidence == 0.84


def test_fusion_flags_synchronisation_mismatch_as_anomaly():
    radar_rows = generate_radar_rows(count=1)
    camera_rows = generate_camera_rows(count=1)
    imu_rows = generate_imu_rows(count=1)
    camera_rows[0]["timestamp"] = "2030-01-01T00:00:00+00:00"

    fused_rows = fuse_sensor_rows(radar_rows, camera_rows, imu_rows, sync_window_ms=100.0)

    assert fused_rows[0]["fusion_status"] == "Rejected"
    assert fused_rows[0]["anomaly_detected"] == "true"

