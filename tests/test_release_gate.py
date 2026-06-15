from dashboard.utils.scoring import evaluate_release_gate


def test_release_gate_returns_go_when_all_conditions_pass():
    gate = evaluate_release_gate(
        sensor_metrics={"system_health": "Green", "validity_percent": 100.0},
        defect_summary={"open_critical_defects": 0, "release_blocking_defects": 0},
        test_summary={"mandatory_tests_passed": True},
        configuration_baseline_complete=True,
        interface_document_complete=True,
        verification_summary_complete=True,
        checklist_complete=True,
    )

    assert gate.status == "Go"
    assert gate.reasons == []


def test_release_gate_returns_go_with_risk_for_non_blocking_gap():
    gate = evaluate_release_gate(
        sensor_metrics={"system_health": "Amber", "validity_percent": 100.0},
        defect_summary={"open_critical_defects": 0, "release_blocking_defects": 0},
        test_summary={"mandatory_tests_passed": True},
        configuration_baseline_complete=True,
        interface_document_complete=True,
        verification_summary_complete=True,
        checklist_complete=True,
    )

    assert gate.status == "Go with Risk"
    assert "System health = Green" in gate.reasons


def test_release_gate_returns_no_go_for_critical_defect():
    gate = evaluate_release_gate(
        sensor_metrics={"system_health": "Green", "validity_percent": 100.0},
        defect_summary={"open_critical_defects": 1, "release_blocking_defects": 1},
        test_summary={"mandatory_tests_passed": True},
        configuration_baseline_complete=True,
        interface_document_complete=True,
        verification_summary_complete=True,
        checklist_complete=True,
    )

    assert gate.status == "No-Go"
    assert "No open Critical or release-blocking defects" in gate.reasons


def test_release_gate_returns_no_go_for_failed_mandatory_tests():
    gate = evaluate_release_gate(
        sensor_metrics={"system_health": "Green", "validity_percent": 100.0},
        defect_summary={"open_critical_defects": 0, "release_blocking_defects": 0},
        test_summary={"mandatory_tests_passed": False},
        configuration_baseline_complete=True,
        interface_document_complete=True,
        verification_summary_complete=True,
        checklist_complete=True,
    )

    assert gate.status == "No-Go"
    assert "All mandatory tests passed" in gate.reasons


def test_release_gate_blocks_low_fusion_success_rate():
    gate = evaluate_release_gate(
        sensor_metrics={"system_health": "Green", "validity_percent": 100.0},
        defect_summary={"open_critical_defects": 0, "release_blocking_defects": 0},
        test_summary={"mandatory_tests_passed": True},
        configuration_baseline_complete=True,
        interface_document_complete=True,
        verification_summary_complete=True,
        checklist_complete=True,
        fusion_metrics={"sensor_health": "Red", "fusion_success_rate": 80.0, "sync_quality_percent": 100.0},
    )

    assert gate.status == "No-Go"
    assert "Fusion success rate threshold passed" in gate.reasons


def test_release_gate_blocks_low_synchronisation_quality():
    gate = evaluate_release_gate(
        sensor_metrics={"system_health": "Green", "validity_percent": 100.0},
        defect_summary={"open_critical_defects": 0, "release_blocking_defects": 0},
        test_summary={"mandatory_tests_passed": True},
        configuration_baseline_complete=True,
        interface_document_complete=True,
        verification_summary_complete=True,
        checklist_complete=True,
        fusion_metrics={"sensor_health": "Red", "fusion_success_rate": 100.0, "sync_quality_percent": 80.0},
    )

    assert gate.status == "No-Go"
    assert "Sensor synchronisation quality threshold passed" in gate.reasons
