from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from generate_radar_data import FIELDNAMES, generate_radar_rows  # noqa: E402


def test_radar_rows_contain_required_fields_and_valid_ranges():
    rows = generate_radar_rows(count=5)

    assert len(rows) == 5
    assert set(FIELDNAMES).issubset(rows[0].keys())
    for row in rows:
        assert 0.0 <= float(row["range_m"]) <= 250.0
        assert -80.0 <= float(row["relative_velocity_mps"]) <= 80.0
        assert -180.0 <= float(row["azimuth_deg"]) <= 180.0
        assert 0.0 <= float(row["radar_confidence"]) <= 1.0


def test_radar_anomaly_mode_injects_low_confidence_error():
    rows = generate_radar_rows(count=10, include_anomalies=True)

    assert any(float(row["radar_confidence"]) < 0.6 for row in rows)
    assert any(row["error_flag"] == "true" for row in rows)

