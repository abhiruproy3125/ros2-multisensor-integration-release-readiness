"""Process the fused sensor stream into health-monitor evidence."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "fused_sensor_stream.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "processed_sensor_data.csv"
OUTPUT_FIELDS = [
    "timestamp",
    "sensor_id",
    "valid_message",
    "latency_ms",
    "derived_status",
    "anomaly_detected",
    "fusion_status",
    "fusion_confidence",
    "sync_delta_ms",
]


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def parse_bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def process_fused_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    processed_rows: list[dict[str, str]] = []
    previous_timestamp: datetime | None = None

    for row in rows:
        timestamp = parse_timestamp(row["timestamp"])
        latency_ms = 0.0
        if previous_timestamp is not None:
            latency_ms = max((timestamp - previous_timestamp).total_seconds() * 1000.0, 0.0)
        previous_timestamp = timestamp

        fusion_status = row.get("fusion_status", "Rejected")
        anomaly_detected = parse_bool(row.get("anomaly_detected", "true"))
        fusion_confidence = float(row.get("fusion_confidence") or 0.0)
        valid_message = fusion_status == "Fused" and not anomaly_detected and fusion_confidence >= 0.75

        if valid_message:
            derived_status = "Green"
        elif fusion_status == "Warning" and not anomaly_detected:
            derived_status = "Amber"
        else:
            derived_status = "Red"

        processed_rows.append(
            {
                "timestamp": row["timestamp"],
                "sensor_id": "sensor_fusion",
                "valid_message": str(valid_message).lower(),
                "latency_ms": f"{latency_ms:.1f}",
                "derived_status": derived_status,
                "anomaly_detected": str(anomaly_detected).lower(),
                "fusion_status": fusion_status,
                "fusion_confidence": f"{fusion_confidence:.3f}",
                "sync_delta_ms": row.get("sync_delta_ms", "0.0"),
            }
        )

    return processed_rows


def write_processed_data(rows: list[dict[str, str]], output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Process fused stream health evidence.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    rows = process_fused_rows(read_csv(args.input))
    output_path = write_processed_data(rows, args.output)
    print(f"Processed {len(rows)} fused stream messages: {output_path}")


if __name__ == "__main__":
    main()
