"""Scoring and release-gate logic for dashboard and tests."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd


VALIDITY_THRESHOLD_PERCENT = 95.0
FUSION_SUCCESS_THRESHOLD_PERCENT = 95.0
SYNC_QUALITY_THRESHOLD_PERCENT = 95.0
SYNC_WARNING_THRESHOLD_MS = 100.0
OPEN_STATES = {"open", "in progress", "resolved"}
PASS_STATES = {"pass", "passed"}
BASELINE_REQUIRED_FIELDS = {
    "OS",
    "ROS2 version",
    "Python version",
    "Project version",
    "Message schema",
    "Test suite",
    "Release candidate",
}


@dataclass(frozen=True)
class ReleaseGateResult:
    status: str
    system_health: str
    reasons: list[str]
    conditions: dict[str, bool]


def to_bool_series(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().isin({"true", "1", "yes", "y"})


def calculate_sensor_metrics(sample_sensor: pd.DataFrame, processed_sensor: pd.DataFrame) -> dict[str, float | int | str]:
    total_messages = int(len(processed_sensor))
    valid_messages = int(to_bool_series(processed_sensor.get("valid_message", pd.Series(dtype=str))).sum())
    invalid_messages = max(total_messages - valid_messages, 0)
    anomaly_count = int(to_bool_series(processed_sensor.get("anomaly_detected", pd.Series(dtype=str))).sum())

    latency = pd.to_numeric(processed_sensor.get("latency_ms", pd.Series(dtype=float)), errors="coerce").fillna(0.0)
    average_latency_ms = float(round(latency.mean(), 2)) if not latency.empty else 0.0
    max_latency_ms = float(round(latency.max(), 2)) if not latency.empty else 0.0
    validity_percent = float(round((valid_messages / total_messages * 100.0), 2)) if total_messages else 0.0

    error_flag_count = int(to_bool_series(sample_sensor.get("error_flag", pd.Series(dtype=str))).sum())

    if total_messages == 0 or validity_percent < VALIDITY_THRESHOLD_PERCENT or anomaly_count > 0:
        system_health = "Red"
    elif validity_percent < 100.0 or max_latency_ms > 500.0:
        system_health = "Amber"
    else:
        system_health = "Green"

    return {
        "total_messages": total_messages,
        "valid_messages": valid_messages,
        "invalid_messages": invalid_messages,
        "validity_percent": validity_percent,
        "average_latency_ms": average_latency_ms,
        "max_latency_ms": max_latency_ms,
        "anomaly_count": anomaly_count,
        "error_flag_count": error_flag_count,
        "system_health": system_health,
    }


def calculate_multi_sensor_metrics(
    radar: pd.DataFrame,
    camera: pd.DataFrame,
    imu: pd.DataFrame,
    fused_stream: pd.DataFrame,
) -> dict[str, float | int | str]:
    radar_errors = int(to_bool_series(radar.get("error_flag", pd.Series(dtype=str))).sum())
    camera_errors = int(to_bool_series(camera.get("error_flag", pd.Series(dtype=str))).sum())
    imu_errors = int(to_bool_series(imu.get("error_flag", pd.Series(dtype=str))).sum())
    sensor_error_count = radar_errors + camera_errors + imu_errors

    total_fused = int(len(fused_stream))
    fusion_status = fused_stream.get("fusion_status", pd.Series(dtype=str)).astype(str).str.strip().str.lower()
    fused_success_count = int((fusion_status == "fused").sum())
    anomaly_count = int(to_bool_series(fused_stream.get("anomaly_detected", pd.Series(dtype=str))).sum())
    sync_delta = pd.to_numeric(fused_stream.get("sync_delta_ms", pd.Series(dtype=float)), errors="coerce").fillna(0.0)
    sync_warning_count = int((sync_delta > SYNC_WARNING_THRESHOLD_MS).sum()) if not sync_delta.empty else 0
    fusion_success_rate = round((fused_success_count / total_fused * 100.0), 2) if total_fused else 0.0
    sync_quality_percent = round(((total_fused - sync_warning_count) / total_fused * 100.0), 2) if total_fused else 0.0
    average_sync_delta_ms = round(float(sync_delta.mean()), 2) if not sync_delta.empty else 0.0

    if total_fused == 0 or fusion_success_rate < FUSION_SUCCESS_THRESHOLD_PERCENT or sync_quality_percent < SYNC_QUALITY_THRESHOLD_PERCENT:
        sensor_health = "Red"
    elif anomaly_count > 0 or sensor_error_count > 0 or sync_warning_count > 0:
        sensor_health = "Amber"
    else:
        sensor_health = "Green"

    return {
        "total_radar_messages": int(len(radar)),
        "total_camera_detections": int(len(camera)),
        "total_imu_messages": int(len(imu)),
        "total_fused_objects": total_fused,
        "fused_success_count": fused_success_count,
        "fusion_success_rate": fusion_success_rate,
        "sensor_error_count": sensor_error_count,
        "radar_error_count": radar_errors,
        "camera_error_count": camera_errors,
        "imu_error_count": imu_errors,
        "sync_warning_count": sync_warning_count,
        "sync_quality_percent": sync_quality_percent,
        "average_sync_delta_ms": average_sync_delta_ms,
        "fusion_anomaly_count": anomaly_count,
        "sensor_health": sensor_health,
    }


def calculate_sensor_health_status(radar: pd.DataFrame, camera: pd.DataFrame, imu: pd.DataFrame) -> dict[str, str]:
    radar_confidence = pd.to_numeric(radar.get("radar_confidence", pd.Series(dtype=float)), errors="coerce")
    camera_confidence = pd.to_numeric(camera.get("camera_confidence", pd.Series(dtype=float)), errors="coerce")
    radar_errors = int(to_bool_series(radar.get("error_flag", pd.Series(dtype=str))).sum())
    camera_errors = int(to_bool_series(camera.get("error_flag", pd.Series(dtype=str))).sum())
    imu_errors = int(to_bool_series(imu.get("error_flag", pd.Series(dtype=str))).sum())
    unstable_imu = int((imu.get("imu_status", pd.Series(dtype=str)).astype(str).str.lower() == "unstable").sum())

    return {
        "radar": _status_from_quality(len(radar), float(radar_confidence.mean()) if not radar_confidence.empty else 0.0, radar_errors),
        "camera": _status_from_quality(len(camera), float(camera_confidence.mean()) if not camera_confidence.empty else 0.0, camera_errors),
        "imu": "Red" if len(imu) == 0 or imu_errors > 0 or unstable_imu > 0 else "Green",
    }


def calculate_defect_summary(defects: pd.DataFrame) -> dict[str, int]:
    if defects.empty:
        return {
            "total_defects": 0,
            "open_defects": 0,
            "open_critical_defects": 0,
            "open_high_defects": 0,
            "release_blocking_defects": 0,
        }

    severity = defects.get("severity", pd.Series(dtype=str)).astype(str).str.strip().str.lower()
    status = defects.get("status", pd.Series(dtype=str)).astype(str).str.strip().str.lower()
    release_blocker = to_bool_series(defects.get("release_blocker", pd.Series(dtype=str)))
    is_open = status.isin(OPEN_STATES)

    return {
        "total_defects": int(len(defects)),
        "open_defects": int(is_open.sum()),
        "open_critical_defects": int(((severity == "critical") & is_open).sum()),
        "open_high_defects": int(((severity == "high") & is_open).sum()),
        "release_blocking_defects": int((release_blocker & is_open).sum()),
    }


def calculate_test_summary(test_results: pd.DataFrame) -> dict[str, int | bool]:
    if test_results.empty:
        return {"total_tests": 0, "tests_passed": 0, "tests_failed": 0, "mandatory_tests_passed": False}

    result = test_results.get("result", pd.Series(dtype=str)).astype(str).str.strip().str.lower()
    passed = result.isin(PASS_STATES)
    return {
        "total_tests": int(len(test_results)),
        "tests_passed": int(passed.sum()),
        "tests_failed": int((~passed).sum()),
        "mandatory_tests_passed": bool(passed.all()),
    }


def baseline_completeness(configuration_baseline: dict[str, str]) -> dict[str, object]:
    present = {key for key, value in configuration_baseline.items() if str(value).strip()}
    missing = sorted(BASELINE_REQUIRED_FIELDS - present)
    return {
        "complete": len(missing) == 0,
        "missing": missing,
        "present_count": len(BASELINE_REQUIRED_FIELDS) - len(missing),
        "required_count": len(BASELINE_REQUIRED_FIELDS),
    }


def evaluate_release_gate(
    sensor_metrics: dict[str, float | int | str],
    defect_summary: dict[str, int],
    test_summary: dict[str, int | bool],
    configuration_baseline_complete: bool,
    interface_document_complete: bool,
    verification_summary_complete: bool,
    checklist_complete: bool,
    fusion_metrics: dict[str, float | int | str] | None = None,
) -> ReleaseGateResult:
    fusion_metrics = fusion_metrics or {}
    system_health = str(fusion_metrics.get("sensor_health", sensor_metrics.get("system_health", "Red")))
    conditions = {
        "No open Critical or release-blocking defects": defect_summary["open_critical_defects"] == 0
        and defect_summary["release_blocking_defects"] == 0,
        "All mandatory tests passed": bool(test_summary["mandatory_tests_passed"]),
        "System health = Green": system_health == "Green",
        "Sensor validity threshold passed": sensor_metrics["validity_percent"] >= VALIDITY_THRESHOLD_PERCENT,
        "Fusion success rate threshold passed": float(fusion_metrics.get("fusion_success_rate", 100.0))
        >= FUSION_SUCCESS_THRESHOLD_PERCENT,
        "Sensor synchronisation quality threshold passed": float(fusion_metrics.get("sync_quality_percent", 100.0))
        >= SYNC_QUALITY_THRESHOLD_PERCENT,
        "Interface document complete": interface_document_complete,
        "Configuration baseline documented": configuration_baseline_complete,
        "Verification summary complete": verification_summary_complete,
        "Release-readiness checklist complete": checklist_complete,
    }
    reasons = [name for name, passed in conditions.items() if not passed]

    hard_blocked = any(
        [
            not conditions["No open Critical or release-blocking defects"],
            not conditions["All mandatory tests passed"],
            system_health == "Red",
            not conditions["Fusion success rate threshold passed"],
            not conditions["Sensor synchronisation quality threshold passed"],
            not conditions["Configuration baseline documented"],
            not conditions["Verification summary complete"],
        ]
    )

    if hard_blocked:
        status = "No-Go"
    elif all(conditions.values()):
        status = "Go with Risk" if defect_summary.get("open_high_defects", 0) > 0 else "Go"
    else:
        status = "Go with Risk"

    return ReleaseGateResult(
        status=status,
        system_health=system_health,
        reasons=reasons,
        conditions=conditions,
    )


def build_release_report(
    sensor_metrics: dict[str, float | int | str],
    defect_summary: dict[str, int],
    test_summary: dict[str, int | bool],
    gate: ReleaseGateResult,
    defects: pd.DataFrame,
    test_results: pd.DataFrame,
    configuration_baseline: dict[str, str],
    fusion_metrics: dict[str, float | int | str] | None = None,
) -> str:
    fusion_metrics = fusion_metrics or {}
    open_defects = defects[
        defects.get("status", pd.Series(dtype=str)).astype(str).str.strip().str.lower().isin(OPEN_STATES)
    ] if not defects.empty else pd.DataFrame()
    failed_tests = test_results[
        ~test_results.get("result", pd.Series(dtype=str)).astype(str).str.strip().str.lower().isin(PASS_STATES)
    ] if not test_results.empty else pd.DataFrame()

    open_defect_lines = _rows_to_markdown(open_defects, ["defect_id", "title", "severity", "status", "release_blocker"])
    failed_test_lines = _rows_to_markdown(failed_tests, ["test_id", "test_name", "linked_requirement", "result"])
    checklist_lines = "\n".join(
        f"- {name}: {'Pass' if passed else 'Fail'}" for name, passed in gate.conditions.items()
    )
    baseline_lines = "\n".join(f"- {key}: {value}" for key, value in configuration_baseline.items())
    next_actions = _recommended_actions(gate)

    return f"""# Release-Readiness Report

## Release Decision

| Item | Value |
| --- | --- |
| Decision | {gate.status} |
| System health | {gate.system_health} |
| Report date | {date.today().isoformat()} |

## Key Metrics

| Metric | Value |
| --- | --- |
| Messages processed | {sensor_metrics['total_messages']} |
| Data validity | {sensor_metrics['validity_percent']:.2f}% |
| Average latency | {sensor_metrics['average_latency_ms']:.2f} ms |
| Fused objects | {fusion_metrics.get('total_fused_objects', 'N/A')} |
| Fusion success rate | {fusion_metrics.get('fusion_success_rate', 'N/A')}% |
| Synchronisation quality | {fusion_metrics.get('sync_quality_percent', 'N/A')}% |
| Fusion anomalies | {fusion_metrics.get('fusion_anomaly_count', 'N/A')} |
| Open Critical defects | {defect_summary['open_critical_defects']} |
| Open High defects | {defect_summary['open_high_defects']} |
| Tests passed | {test_summary['tests_passed']} of {test_summary['total_tests']} |

## Open Defects

{open_defect_lines}

## Failed Tests

{failed_test_lines}

## Readiness Checklist

{checklist_lines}

## Configuration Baseline

{baseline_lines}

## Recommended Next Actions

{next_actions}
"""


def write_release_report(report_markdown: str, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report_markdown, encoding="utf-8")
    return output_path


def _rows_to_markdown(frame: pd.DataFrame, columns: list[str]) -> str:
    if frame.empty:
        return "No records."
    available_columns = [column for column in columns if column in frame.columns]
    rows = frame[available_columns].fillna("").astype(str).to_dict(orient="records")
    header = "| " + " | ".join(available_columns) + " |"
    separator = "| " + " | ".join("---" for _ in available_columns) + " |"
    body = ["| " + " | ".join(row[column] for column in available_columns) + " |" for row in rows]
    return "\n".join([header, separator, *body])


def _recommended_actions(gate: ReleaseGateResult) -> str:
    if gate.status == "Go":
        return "- Preserve the release evidence pack and tag the release candidate."
    return "\n".join(f"- Resolve or document: {reason}" for reason in gate.reasons)


def _status_from_quality(message_count: int, average_confidence: float, error_count: int) -> str:
    if message_count == 0 or error_count > 0 or average_confidence < 0.6:
        return "Red"
    if average_confidence < 0.8:
        return "Amber"
    return "Green"
