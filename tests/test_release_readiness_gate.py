from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from generate_release_report import (  # noqa: E402
    HealthSummary,
    evaluate_release_readiness,
    has_open_critical_defects,
    mandatory_tests_passed,
    summarise_health,
)


def test_release_gate_passes_when_all_mandatory_criteria_are_met():
    health = HealthSummary(
        total_messages=10,
        valid_messages=10,
        validity_percent=100.0,
        max_latency_ms=100.0,
        anomaly_count=0,
        system_health="Green",
    )
    defects = [
        {
            "defect_id": "DEF-001",
            "severity": "Low",
            "status": "Open",
            "release_blocker": "false",
        }
    ]
    tests = [{"test_id": "TC-001", "result": "Pass"}]

    decision = evaluate_release_readiness(health, defects, tests)

    assert decision.ready is True
    assert decision.decision == "Ready"


def test_release_gate_blocks_open_critical_defects():
    health = HealthSummary(
        total_messages=10,
        valid_messages=10,
        validity_percent=100.0,
        max_latency_ms=100.0,
        anomaly_count=0,
        system_health="Green",
    )
    defects = [
        {
            "defect_id": "DEF-999",
            "severity": "Critical",
            "status": "Open",
            "release_blocker": "true",
        }
    ]
    tests = [{"test_id": "TC-001", "result": "Pass"}]

    decision = evaluate_release_readiness(health, defects, tests)

    assert has_open_critical_defects(defects) is True
    assert decision.ready is False
    assert decision.decision == "Not Ready"


def test_release_gate_blocks_failed_mandatory_tests():
    health = HealthSummary(
        total_messages=10,
        valid_messages=10,
        validity_percent=100.0,
        max_latency_ms=100.0,
        anomaly_count=0,
        system_health="Green",
    )
    defects = []
    tests = [{"test_id": "TC-001", "result": "Fail"}]

    decision = evaluate_release_readiness(health, defects, tests)

    assert mandatory_tests_passed(tests) is False
    assert decision.ready is False


def test_health_summary_turns_red_when_anomalies_exist():
    processed_rows = [
        {
            "valid_message": "true",
            "latency_ms": "100.0",
            "anomaly_detected": "false",
        },
        {
            "valid_message": "false",
            "latency_ms": "1200.0",
            "anomaly_detected": "true",
        },
    ]

    health = summarise_health(processed_rows)

    assert health.system_health == "Red"
    assert health.validity_percent == 50.0

