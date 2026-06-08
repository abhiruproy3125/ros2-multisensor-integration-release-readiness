"""Generate deterministic simulated sensor data for the fallback pipeline."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "sample_sensor_data.csv"
FIELDNAMES = [
    "timestamp",
    "sensor_id",
    "position_x",
    "position_y",
    "velocity",
    "signal_quality",
    "error_flag",
]


def generate_sensor_rows(count: int = 60, include_anomalies: bool = False) -> list[dict[str, str]]:
    """Create predictable sensor rows that are suitable for tests and demos."""

    start_time = datetime.now(timezone.utc).replace(microsecond=0)
    rows: list[dict[str, str]] = []

    for index in range(count):
        timestamp = start_time + timedelta(milliseconds=100 * index)
        position_x = round(10.0 + index * 0.25, 3)
        position_y = round(5.0 + index * 0.15, 3)
        velocity = round(2.0 + (index % 8) * 0.2, 3)
        signal_quality = round(0.98 - (index % 5) * 0.01, 3)
        error_flag = "false"

        if include_anomalies and index == count // 2:
            velocity = -3.0
            signal_quality = 0.25
            error_flag = "true"

        rows.append(
            {
                "timestamp": timestamp.isoformat(),
                "sensor_id": "sensor_alpha",
                "position_x": str(position_x),
                "position_y": str(position_y),
                "velocity": str(velocity),
                "signal_quality": str(signal_quality),
                "error_flag": error_flag,
            }
        )

    return rows


def write_sensor_data(rows: list[dict[str, str]], output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simulated sensor data.")
    parser.add_argument("--count", type=int, default=60, help="Number of messages to generate.")
    parser.add_argument(
        "--include-anomalies",
        action="store_true",
        help="Inject one invalid message for negative-path demonstrations.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output CSV path.",
    )
    args = parser.parse_args()

    rows = generate_sensor_rows(count=args.count, include_anomalies=args.include_anomalies)
    output_path = write_sensor_data(rows, args.output)
    print(f"Generated {len(rows)} sensor messages: {output_path}")


if __name__ == "__main__":
    main()

