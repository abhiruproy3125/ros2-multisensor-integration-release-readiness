"""Generate deterministic simulated camera detections for the fallback pipeline."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "camera_data.csv"
FIELDNAMES = [
    "timestamp",
    "camera_object_id",
    "object_class",
    "bbox_x",
    "bbox_y",
    "bbox_width",
    "bbox_height",
    "camera_confidence",
    "error_flag",
]
OBJECT_CLASSES = ["vehicle", "pedestrian", "cyclist"]


def generate_camera_rows(count: int = 60, include_anomalies: bool = False) -> list[dict[str, str]]:
    start_time = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=35)
    rows: list[dict[str, str]] = []

    for index in range(count):
        confidence = round(0.94 - (index % 5) * 0.012, 3)
        error_flag = "false"
        if include_anomalies and index == count // 3:
            confidence = 0.38
            error_flag = "true"

        rows.append(
            {
                "timestamp": (start_time + timedelta(milliseconds=100 * index)).isoformat(),
                "camera_object_id": f"camera_obj_{index:03d}",
                "object_class": OBJECT_CLASSES[index % len(OBJECT_CLASSES)],
                "bbox_x": str(120 + index * 2),
                "bbox_y": str(80 + index),
                "bbox_width": str(48 + index % 8),
                "bbox_height": str(36 + index % 6),
                "camera_confidence": f"{confidence:.3f}",
                "error_flag": error_flag,
            }
        )

    return rows


def write_camera_data(rows: list[dict[str, str]], output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simulated camera detections.")
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--include-anomalies", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    rows = generate_camera_rows(count=args.count, include_anomalies=args.include_anomalies)
    output_path = write_camera_data(rows, args.output)
    print(f"Generated {len(rows)} camera detections: {output_path}")


if __name__ == "__main__":
    main()
