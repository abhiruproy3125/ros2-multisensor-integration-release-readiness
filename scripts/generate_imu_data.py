"""Generate deterministic simulated IMU motion data for the fallback pipeline."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "imu_data.csv"
FIELDNAMES = [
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


def classify_imu_status(acceleration_x: float, acceleration_y: float, gyro_z: float) -> str:
    if abs(acceleration_x) > 3.0 or abs(acceleration_y) > 3.0 or abs(gyro_z) > 1.4:
        return "unstable"
    if abs(gyro_z) > 0.55:
        return "turning"
    if abs(acceleration_x) > 1.2 or abs(acceleration_y) > 1.2:
        return "accelerating"
    return "stable"


def generate_imu_rows(count: int = 60, include_anomalies: bool = False) -> list[dict[str, str]]:
    start_time = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=20)
    rows: list[dict[str, str]] = []

    for index in range(count):
        acceleration_x = 0.2 + (index % 6) * 0.08
        acceleration_y = 0.05 + (index % 4) * 0.05
        acceleration_z = 9.81
        gyro_x = 0.01 * (index % 3)
        gyro_y = 0.02 * (index % 2)
        gyro_z = 0.08 * (index % 5)
        error_flag = "false"

        if include_anomalies and index == count // 2:
            acceleration_x = 4.2
            gyro_z = 1.8
            error_flag = "true"

        imu_status = classify_imu_status(acceleration_x, acceleration_y, gyro_z)
        rows.append(
            {
                "timestamp": (start_time + timedelta(milliseconds=100 * index)).isoformat(),
                "acceleration_x": f"{acceleration_x:.3f}",
                "acceleration_y": f"{acceleration_y:.3f}",
                "acceleration_z": f"{acceleration_z:.3f}",
                "gyro_x": f"{gyro_x:.3f}",
                "gyro_y": f"{gyro_y:.3f}",
                "gyro_z": f"{gyro_z:.3f}",
                "imu_status": imu_status,
                "error_flag": error_flag,
            }
        )

    return rows


def write_imu_data(rows: list[dict[str, str]], output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simulated IMU data.")
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--include-anomalies", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    rows = generate_imu_rows(count=args.count, include_anomalies=args.include_anomalies)
    output_path = write_imu_data(rows, args.output)
    print(f"Generated {len(rows)} IMU messages: {output_path}")


if __name__ == "__main__":
    main()
