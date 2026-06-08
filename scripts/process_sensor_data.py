"""Validate sensor data and produce processed fallback evidence."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "sample_sensor_data.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "processed_sensor_data.csv"
INPUT_FIELDS = [
    "timestamp",
    "sensor_id",
    "position_x",
    "position_y",
    "velocity",
    "signal_quality",
    "error_flag",
]
OUTPUT_FIELDS = [
    "timestamp",
    "sensor_id",
    "valid_message",
    "latency_ms",
    "derived_status",
    "anomaly_detected",
]
MAX_GREEN_GAP_MS = 500.0
MAX_AMBER_GAP_MS = 1000.0


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def parse_bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def validate_sensor_row(row: dict[str, str]) -> tuple[bool, list[str]]:
    """Validate one sensor message against sensor_msg_v1 rules."""

    errors: list[str] = []
    missing = [field for field in INPUT_FIELDS if field not in row or row[field] == ""]
    if missing:
        errors.append(f"missing_fields:{','.join(missing)}")
        return False, errors

    try:
        parse_timestamp(row["timestamp"])
    except ValueError:
        errors.append("invalid_timestamp")

    try:
        position_x = float(row["position_x"])
        position_y = float(row["position_y"])
        velocity = float(row["velocity"])
        signal_quality = float(row["signal_quality"])
    except ValueError:
        errors.append("non_numeric_value")
        return False, errors

    if not -1000.0 <= position_x <= 1000.0:
        errors.append("position_x_out_of_range")
    if not -1000.0 <= position_y <= 1000.0:
        errors.append("position_y_out_of_range")
    if not 0.0 <= velocity <= 50.0:
        errors.append("velocity_out_of_range")
    if not 0.0 <= signal_quality <= 1.0:
        errors.append("signal_quality_out_of_range")
    if parse_bool(row["error_flag"]):
        errors.append("source_error_flag")

    return len(errors) == 0, errors


def classify_message(valid_message: bool, latency_ms: float) -> tuple[str, bool]:
    if not valid_message or latency_ms > MAX_AMBER_GAP_MS:
        return "Red", True
    if latency_ms > MAX_GREEN_GAP_MS:
        return "Amber", True
    return "Green", False


def process_sensor_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    processed_rows: list[dict[str, str]] = []
    previous_timestamp_by_sensor: dict[str, datetime] = {}

    for row in rows:
        valid_message, _errors = validate_sensor_row(row)
        sensor_id = row.get("sensor_id", "")

        latency_ms = 0.0
        try:
            timestamp = parse_timestamp(row["timestamp"])
            previous_timestamp = previous_timestamp_by_sensor.get(sensor_id)
            if previous_timestamp is not None:
                latency_ms = max((timestamp - previous_timestamp).total_seconds() * 1000.0, 0.0)
            previous_timestamp_by_sensor[sensor_id] = timestamp
        except (KeyError, ValueError):
            valid_message = False

        derived_status, anomaly_detected = classify_message(valid_message, latency_ms)
        processed_rows.append(
            {
                "timestamp": row.get("timestamp", ""),
                "sensor_id": sensor_id,
                "valid_message": str(valid_message).lower(),
                "latency_ms": f"{latency_ms:.1f}",
                "derived_status": derived_status,
                "anomaly_detected": str(anomaly_detected).lower(),
            }
        )

    return processed_rows


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def write_processed_data(rows: list[dict[str, str]], output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Process simulated sensor data.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Input sensor CSV path.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output processed CSV path.")
    args = parser.parse_args()

    rows = read_csv(args.input)
    processed_rows = process_sensor_rows(rows)
    output_path = write_processed_data(processed_rows, args.output)
    print(f"Processed {len(processed_rows)} sensor messages: {output_path}")


if __name__ == "__main__":
    main()

