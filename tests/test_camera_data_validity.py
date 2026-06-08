from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from generate_camera_data import FIELDNAMES, OBJECT_CLASSES, generate_camera_rows  # noqa: E402


def test_camera_rows_contain_required_fields_and_valid_ranges():
    rows = generate_camera_rows(count=5)

    assert len(rows) == 5
    assert set(FIELDNAMES).issubset(rows[0].keys())
    for row in rows:
        assert row["object_class"] in OBJECT_CLASSES
        assert int(row["bbox_x"]) >= 0
        assert int(row["bbox_y"]) >= 0
        assert int(row["bbox_width"]) > 0
        assert int(row["bbox_height"]) > 0
        assert 0.0 <= float(row["camera_confidence"]) <= 1.0


def test_camera_anomaly_mode_injects_low_confidence_error():
    rows = generate_camera_rows(count=10, include_anomalies=True)

    assert any(float(row["camera_confidence"]) < 0.6 for row in rows)
    assert any(row["error_flag"] == "true" for row in rows)

