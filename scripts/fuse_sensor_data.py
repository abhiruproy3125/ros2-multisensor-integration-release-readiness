"""Fuse simulated radar, camera, and IMU streams into one fallback evidence stream."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RADAR = PROJECT_ROOT / "data" / "radar_data.csv"
DEFAULT_CAMERA = PROJECT_ROOT / "data" / "camera_data.csv"
DEFAULT_IMU = PROJECT_ROOT / "data" / "imu_data.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "fused_sensor_stream.csv"
FUSION_FIELDS = [
    "timestamp",
    "fused_object_id",
    "source_radar_id",
    "source_camera_id",
    "object_class",
    "estimated_distance_m",
    "estimated_relative_velocity_mps",
    "azimuth_deg",
    "fusion_confidence",
    "imu_motion_state",
    "fusion_status",
    "anomaly_detected",
    "sync_delta_ms",
]

SYNC_WINDOW_MS = 100.0
RADAR_CONFIDENCE_THRESHOLD = 0.60
CAMERA_CONFIDENCE_THRESHOLD = 0.60
IMU_STATUS_SCORE = {
    "stable": 1.0,
    "accelerating": 0.85,
    "turning": 0.75,
    "unstable": 0.25,
}


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def parse_bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def nearest_by_timestamp(
    source_timestamp: datetime,
    candidates: list[dict[str, str]],
    timestamp_field: str = "timestamp",
) -> tuple[dict[str, str] | None, float]:
    nearest: dict[str, str] | None = None
    nearest_delta_ms = float("inf")

    for candidate in candidates:
        candidate_timestamp = parse_timestamp(candidate[timestamp_field])
        delta_ms = abs((source_timestamp - candidate_timestamp).total_seconds() * 1000.0)
        if delta_ms < nearest_delta_ms:
            nearest = candidate
            nearest_delta_ms = delta_ms

    return nearest, nearest_delta_ms


def calculate_fusion_confidence(radar_confidence: float, camera_confidence: float, imu_status: str) -> float:
    imu_score = IMU_STATUS_SCORE.get(imu_status, 0.5)
    return round((radar_confidence * 0.45) + (camera_confidence * 0.45) + (imu_score * 0.10), 3)


def fuse_sensor_rows(
    radar_rows: list[dict[str, str]],
    camera_rows: list[dict[str, str]],
    imu_rows: list[dict[str, str]],
    sync_window_ms: float = SYNC_WINDOW_MS,
) -> list[dict[str, str]]:
    fused_rows: list[dict[str, str]] = []

    for index, radar_row in enumerate(radar_rows):
        radar_timestamp = parse_timestamp(radar_row["timestamp"])
        camera_row, camera_delta_ms = nearest_by_timestamp(radar_timestamp, camera_rows)
        imu_row, imu_delta_ms = nearest_by_timestamp(radar_timestamp, imu_rows)

        if camera_row is None or imu_row is None:
            continue

        radar_confidence = float(radar_row["radar_confidence"])
        camera_confidence = float(camera_row["camera_confidence"])
        imu_status = imu_row.get("imu_status", "unstable")
        max_sync_delta_ms = max(camera_delta_ms, imu_delta_ms)
        fusion_confidence = calculate_fusion_confidence(radar_confidence, camera_confidence, imu_status)

        anomaly_detected = any(
            [
                radar_confidence < RADAR_CONFIDENCE_THRESHOLD,
                camera_confidence < CAMERA_CONFIDENCE_THRESHOLD,
                max_sync_delta_ms > sync_window_ms,
                imu_status == "unstable",
                parse_bool(radar_row.get("error_flag", "false")),
                parse_bool(camera_row.get("error_flag", "false")),
                parse_bool(imu_row.get("error_flag", "false")),
            ]
        )

        if anomaly_detected:
            fusion_status = "Rejected"
        elif max_sync_delta_ms > sync_window_ms * 0.75:
            fusion_status = "Warning"
        else:
            fusion_status = "Fused"

        fused_rows.append(
            {
                "timestamp": radar_row["timestamp"],
                "fused_object_id": f"fused_obj_{index:03d}",
                "source_radar_id": radar_row["radar_object_id"],
                "source_camera_id": camera_row["camera_object_id"],
                "object_class": camera_row["object_class"],
                "estimated_distance_m": radar_row["range_m"],
                "estimated_relative_velocity_mps": radar_row["relative_velocity_mps"],
                "azimuth_deg": radar_row["azimuth_deg"],
                "fusion_confidence": f"{fusion_confidence:.3f}",
                "imu_motion_state": imu_status,
                "fusion_status": fusion_status,
                "anomaly_detected": str(anomaly_detected).lower(),
                "sync_delta_ms": f"{max_sync_delta_ms:.1f}",
            }
        )

    return fused_rows


def write_fused_stream(rows: list[dict[str, str]], output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FUSION_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Fuse simulated radar, camera, and IMU data.")
    parser.add_argument("--radar", type=Path, default=DEFAULT_RADAR)
    parser.add_argument("--camera", type=Path, default=DEFAULT_CAMERA)
    parser.add_argument("--imu", type=Path, default=DEFAULT_IMU)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--sync-window-ms", type=float, default=SYNC_WINDOW_MS)
    args = parser.parse_args()

    fused_rows = fuse_sensor_rows(
        radar_rows=read_csv(args.radar),
        camera_rows=read_csv(args.camera),
        imu_rows=read_csv(args.imu),
        sync_window_ms=args.sync_window_ms,
    )
    output_path = write_fused_stream(fused_rows, args.output)
    print(f"Generated {len(fused_rows)} fused sensor objects: {output_path}")


if __name__ == "__main__":
    main()

