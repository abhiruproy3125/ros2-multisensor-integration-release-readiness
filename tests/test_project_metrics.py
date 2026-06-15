import pandas as pd

from dashboard.utils.scoring import calculate_defect_summary, calculate_multi_sensor_metrics, calculate_sensor_metrics


def test_sensor_data_validity_percentage_is_calculated():
    sample_sensor = pd.DataFrame(
        [
            {"error_flag": "false"},
            {"error_flag": "false"},
            {"error_flag": "true"},
            {"error_flag": "false"},
        ]
    )
    processed_sensor = pd.DataFrame(
        [
            {"valid_message": "true", "latency_ms": "100.0", "anomaly_detected": "false"},
            {"valid_message": "true", "latency_ms": "110.0", "anomaly_detected": "false"},
            {"valid_message": "false", "latency_ms": "120.0", "anomaly_detected": "true"},
            {"valid_message": "true", "latency_ms": "130.0", "anomaly_detected": "false"},
        ]
    )

    metrics = calculate_sensor_metrics(sample_sensor, processed_sensor)

    assert metrics["total_messages"] == 4
    assert metrics["valid_messages"] == 3
    assert metrics["invalid_messages"] == 1
    assert metrics["validity_percent"] == 75.0
    assert metrics["error_flag_count"] == 1
    assert metrics["system_health"] == "Red"


def test_defect_severity_calculation_counts_open_blockers():
    defects = pd.DataFrame(
        [
            {"severity": "Critical", "status": "Open", "release_blocker": "true"},
            {"severity": "High", "status": "In Progress", "release_blocker": "false"},
            {"severity": "High", "status": "Closed", "release_blocker": "false"},
            {"severity": "Low", "status": "Verified", "release_blocker": "false"},
        ]
    )

    summary = calculate_defect_summary(defects)

    assert summary["total_defects"] == 4
    assert summary["open_defects"] == 2
    assert summary["open_critical_defects"] == 1
    assert summary["open_high_defects"] == 1
    assert summary["release_blocking_defects"] == 1


def test_multi_sensor_metrics_calculate_fusion_quality():
    radar = pd.DataFrame([{"error_flag": "false"}, {"error_flag": "false"}])
    camera = pd.DataFrame([{"error_flag": "false"}, {"error_flag": "false"}])
    imu = pd.DataFrame([{"error_flag": "false"}, {"error_flag": "false"}])
    fused_stream = pd.DataFrame(
        [
            {"fusion_status": "Fused", "anomaly_detected": "false", "sync_delta_ms": "35.0"},
            {"fusion_status": "Rejected", "anomaly_detected": "true", "sync_delta_ms": "135.0"},
        ]
    )

    metrics = calculate_multi_sensor_metrics(radar, camera, imu, fused_stream)

    assert metrics["total_fused_objects"] == 2
    assert metrics["fusion_success_rate"] == 50.0
    assert metrics["sync_warning_count"] == 1
    assert metrics["sync_quality_percent"] == 50.0
    assert metrics["sensor_health"] == "Red"
