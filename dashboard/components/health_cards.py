"""Reusable Streamlit metric cards for release and health status."""

from __future__ import annotations

import streamlit as st


def render_executive_metrics(
    gate_status: str,
    sensor_metrics: dict[str, float | int | str],
    defect_summary: dict[str, int],
    test_summary: dict[str, int | bool],
    baseline_complete: bool,
) -> None:
    status_colour = {"Go": "normal", "Go with Risk": "off", "No-Go": "inverse"}.get(gate_status, "normal")
    health_delta = {
        "Green": "Release evidence is healthy",
        "Amber": "Risk review required",
        "Red": "Action required",
    }.get(str(sensor_metrics["system_health"]), "Unknown")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Release readiness", gate_status, delta_color=status_colour)
    col2.metric("System health", sensor_metrics["system_health"], health_delta)
    col3.metric("Tests passed", f"{test_summary['tests_passed']} / {test_summary['total_tests']}")
    col4.metric("Open Critical defects", defect_summary["open_critical_defects"])

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Open High defects", defect_summary["open_high_defects"])
    col6.metric("Data validity", f"{sensor_metrics['validity_percent']:.2f}%")
    col7.metric("Average latency", f"{sensor_metrics['average_latency_ms']:.2f} ms")
    col8.metric("Baseline", "Complete" if baseline_complete else "Incomplete")

