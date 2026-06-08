"""Generate deterministic simulated radar detections for the fallback pipeline."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "radar_data.csv"
FIELDNAMES = [
    "timestamp",
    "radar_object_id",
    "range_m",
    "relative_velocity_mps",
    "azimuth_deg",
    "radar_confidence",
    "error_flag",
]


def generate_radar_rows(count: int = 60, include_anomalies: bool = False) -> list[dict[str, str]]:
    start_time = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows: list[dict[str, str]] = []

    for index in range(count):
        confidence = round(0.96 - (index % 6) * 0.015, 3)
        error_flag = "false"
        if include_anomalies and index == count // 2:
            confidence = 0.42
            error_flag = "true"

        rows.append(
            {
                "timestamp": (start_time + timedelta(milliseconds=100 * index)).isoformat(),
                "radar_object_id": f"radar_obj_{index:03d}",
                "range_m": f"{35.0 + index * 0.4:.2f}",
                "relative_velocity_mps": f"{-2.0 + (index % 10) * 0.15:.2f}",
                "azimuth_deg": f"{-12.0 + (index % 12) * 2.0:.2f}",
                "radar_confidence": f"{confidence:.3f}",
                "error_flag": error_flag,
            }
        )

    return rows


def write_radar_data(rows: list[dict[str, str]], output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simulated radar data.")
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--include-anomalies", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    rows = generate_radar_rows(count=args.count, include_anomalies=args.include_anomalies)
    output_path = write_radar_data(rows, args.output)
    print(f"Generated {len(rows)} radar detections: {output_path}")


if __name__ == "__main__":
    main()
