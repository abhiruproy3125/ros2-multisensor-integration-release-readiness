from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from generate_sensor_data import FIELDNAMES, generate_sensor_rows  # noqa: E402
from process_sensor_data import process_sensor_rows, validate_sensor_row  # noqa: E402


def test_generated_sensor_data_contains_mandatory_fields():
    rows = generate_sensor_rows(count=5)

    assert len(rows) == 5
    assert set(FIELDNAMES).issubset(rows[0].keys())


def test_invalid_sensor_values_are_rejected():
    row = generate_sensor_rows(count=1)[0]
    row["velocity"] = "-1.0"
    row["signal_quality"] = "1.5"

    valid_message, errors = validate_sensor_row(row)

    assert valid_message is False
    assert "velocity_out_of_range" in errors
    assert "signal_quality_out_of_range" in errors


def test_delayed_message_is_marked_as_anomaly():
    rows = generate_sensor_rows(count=3)
    rows[2]["timestamp"] = "2030-01-01T00:00:02+00:00"

    processed_rows = process_sensor_rows(rows)

    assert processed_rows[2]["derived_status"] == "Red"
    assert processed_rows[2]["anomaly_detected"] == "true"

