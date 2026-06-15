from pathlib import Path

import pandas as pd

from dashboard.utils.data_loader import load_csv_or_empty, load_project_data, parse_markdown_key_value_table


def test_load_csv_or_empty_returns_expected_columns_for_missing_file(tmp_path: Path):
    frame = load_csv_or_empty(tmp_path / "missing.csv", ["alpha", "beta"])

    assert list(frame.columns) == ["alpha", "beta"]
    assert frame.empty


def test_parse_markdown_key_value_table_extracts_baseline_values(tmp_path: Path):
    baseline = tmp_path / "configuration-baseline.md"
    baseline.write_text(
        """# Configuration Baseline

| Baseline Item | Value |
| --- | --- |
| OS | Ubuntu 22.04 WSL2 |
| Python version | 3.10+ |
""",
        encoding="utf-8",
    )

    values = parse_markdown_key_value_table(baseline)

    assert values["OS"] == "Ubuntu 22.04 WSL2"
    assert values["Python version"] == "3.10+"


def test_load_project_data_reads_fallback_evidence(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    pd.DataFrame(
        [{"timestamp": "2026-01-01T00:00:00+00:00", "sensor_id": "sensor_alpha", "error_flag": "false"}]
    ).to_csv(data_dir / "sample_sensor_data.csv", index=False)
    pd.DataFrame(
        [
            {
                "timestamp": "2026-01-01T00:00:00+00:00",
                "sensor_id": "sensor_alpha",
                "valid_message": "true",
                "latency_ms": "0.0",
                "derived_status": "Green",
                "anomaly_detected": "false",
            }
        ]
    ).to_csv(data_dir / "processed_sensor_data.csv", index=False)
    pd.DataFrame([{"test_id": "TC-001", "result": "Pass"}]).to_csv(data_dir / "test_results.csv", index=False)
    pd.DataFrame([{"defect_id": "DEF-001", "severity": "Low", "status": "Open", "release_blocker": "false"}]).to_csv(
        data_dir / "defect_log.csv", index=False
    )
    pd.DataFrame([{"timestamp": "2026-01-01T00:00:00+00:00", "radar_object_id": "radar_obj_001"}]).to_csv(
        data_dir / "radar_data.csv", index=False
    )
    pd.DataFrame([{"timestamp": "2026-01-01T00:00:00+00:00", "camera_object_id": "camera_obj_001"}]).to_csv(
        data_dir / "camera_data.csv", index=False
    )
    pd.DataFrame([{"timestamp": "2026-01-01T00:00:00+00:00", "imu_status": "stable"}]).to_csv(
        data_dir / "imu_data.csv", index=False
    )
    pd.DataFrame([{"timestamp": "2026-01-01T00:00:00+00:00", "fused_object_id": "fused_obj_001"}]).to_csv(
        data_dir / "fused_sensor_stream.csv", index=False
    )
    (tmp_path / "configuration-baseline.md").write_text(
        "| Baseline Item | Value |\n| --- | --- |\n| OS | Ubuntu 22.04 WSL2 |\n",
        encoding="utf-8",
    )
    (tmp_path / "release-readiness-checklist.md").write_text("# Checklist\n", encoding="utf-8")

    project_data = load_project_data(tmp_path)

    assert len(project_data.sample_sensor) == 1
    assert len(project_data.processed_sensor) == 1
    assert len(project_data.test_results) == 1
    assert len(project_data.defects) == 1
    assert len(project_data.radar) == 1
    assert len(project_data.camera) == 1
    assert len(project_data.imu) == 1
    assert len(project_data.fused_stream) == 1
    assert project_data.configuration_baseline["OS"] == "Ubuntu 22.04 WSL2"
    assert project_data.missing_files == []
