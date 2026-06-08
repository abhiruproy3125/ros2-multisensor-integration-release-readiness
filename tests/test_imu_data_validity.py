from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from generate_imu_data import FIELDNAMES, classify_imu_status, generate_imu_rows  # noqa: E402


def test_imu_rows_contain_required_fields_and_valid_statuses():
    rows = generate_imu_rows(count=5)

    assert len(rows) == 5
    assert set(FIELDNAMES).issubset(rows[0].keys())
    for row in rows:
        assert row["imu_status"] in {"stable", "accelerating", "turning", "unstable"}
        assert float(row["acceleration_z"]) > 0.0


def test_imu_status_classification_detects_motion_states():
    assert classify_imu_status(0.1, 0.1, 0.1) == "stable"
    assert classify_imu_status(1.5, 0.1, 0.1) == "accelerating"
    assert classify_imu_status(0.1, 0.1, 0.8) == "turning"
    assert classify_imu_status(4.0, 0.1, 0.1) == "unstable"


def test_imu_anomaly_mode_injects_unstable_error():
    rows = generate_imu_rows(count=10, include_anomalies=True)

    assert any(row["imu_status"] == "unstable" for row in rows)
    assert any(row["error_flag"] == "true" for row in rows)

