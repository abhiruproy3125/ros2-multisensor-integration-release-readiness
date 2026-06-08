"""Streamlit dashboard for integration health and release readiness."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from components.charts import (
    confidence_distribution,
    defects_by_field,
    fused_object_count_over_time,
    fusion_status_breakdown,
    latency_trend,
    signal_quality_distribution,
    sync_delta_distribution,
    tests_by_result,
    valid_invalid_bar,
)
from components.health_cards import render_executive_metrics
from components.release_gate import render_release_gate
from utils.data_loader import PROJECT_ROOT, load_project_data
from utils.scoring import (
    baseline_completeness,
    build_release_report,
    calculate_defect_summary,
    calculate_multi_sensor_metrics,
    calculate_sensor_health_status,
    calculate_sensor_metrics,
    calculate_test_summary,
    evaluate_release_gate,
    write_release_report,
)


REPORT_OUTPUT = PROJECT_ROOT / "reports" / "release_readiness_report.md"


def main() -> None:
    st.set_page_config(
        page_title="ROS2 Release Readiness Simulator",
        page_icon=":bar_chart:",
        layout="wide",
    )

    st.title("ROS2 System Integration & Release Readiness Simulator")
    st.caption("Python fallback dashboard for integration health, V&V evidence, defect governance, and release decisions.")

    data = load_project_data()
    sensor_metrics = calculate_sensor_metrics(data.sample_sensor, data.processed_sensor)
    fusion_metrics = calculate_multi_sensor_metrics(data.radar, data.camera, data.imu, data.fused_stream)
    sensor_health = calculate_sensor_health_status(data.radar, data.camera, data.imu)
    defect_summary = calculate_defect_summary(data.defects)
    test_summary = calculate_test_summary(data.test_results)
    baseline_status = baseline_completeness(data.configuration_baseline)

    interface_document_complete = (PROJECT_ROOT / "interface-control-document.md").exists()
    verification_summary_complete = (PROJECT_ROOT / "verification-summary.md").exists()
    checklist_complete = bool(data.checklist_text.strip())

    gate = evaluate_release_gate(
        sensor_metrics=sensor_metrics,
        defect_summary=defect_summary,
        test_summary=test_summary,
        configuration_baseline_complete=bool(baseline_status["complete"]),
        interface_document_complete=interface_document_complete,
        verification_summary_complete=verification_summary_complete,
        checklist_complete=checklist_complete,
        fusion_metrics=fusion_metrics,
    )

    if data.missing_files:
        st.warning("Missing evidence files: " + ", ".join(data.missing_files))

    tabs = st.tabs(
        [
            "Executive Overview",
            "Multi-Sensor Overview",
            "Sensor Health",
            "Fusion Quality",
            "Fused Object Stream",
            "Defect Governance",
            "Verification Evidence",
            "Configuration Baseline",
            "Release Readiness Gate",
            "Release Report",
        ]
    )

    with tabs[0]:
        st.subheader("Executive Overview")
        render_executive_metrics(
            gate_status=gate.status,
            sensor_metrics=sensor_metrics,
            defect_summary=defect_summary,
            test_summary=test_summary,
            baseline_complete=bool(baseline_status["complete"]),
        )
        st.divider()
        render_release_gate(gate, defect_summary)

    with tabs[1]:
        st.subheader("Multi-Sensor Overview")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Radar messages", fusion_metrics["total_radar_messages"])
        col2.metric("Camera detections", fusion_metrics["total_camera_detections"])
        col3.metric("IMU messages", fusion_metrics["total_imu_messages"])
        col4.metric("Fused objects", fusion_metrics["total_fused_objects"])

        col5, col6, col7, col8 = st.columns(4)
        col5.metric("Fusion success rate", f"{fusion_metrics['fusion_success_rate']:.2f}%")
        col6.metric("Sensor errors", fusion_metrics["sensor_error_count"])
        col7.metric("Sync warnings", fusion_metrics["sync_warning_count"])
        col8.metric("Sync quality", f"{fusion_metrics['sync_quality_percent']:.2f}%")

    with tabs[2]:
        st.subheader("Sensor Health")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Radar health", sensor_health["radar"])
        col2.metric("Camera health", sensor_health["camera"])
        col3.metric("IMU health", sensor_health["imu"])
        col4.metric("Invalid fused messages", sensor_metrics["invalid_messages"])

        chart_col1, chart_col2 = st.columns(2)
        chart_col1.plotly_chart(confidence_distribution(data.radar, "radar_confidence", "Radar confidence distribution"), width="stretch")
        chart_col2.plotly_chart(confidence_distribution(data.camera, "camera_confidence", "Camera confidence distribution"), width="stretch")
        col_a, col_b = st.columns(2)
        col_a.plotly_chart(valid_invalid_bar(sensor_metrics["valid_messages"], sensor_metrics["invalid_messages"]), width="stretch")
        col_b.plotly_chart(latency_trend(data.processed_sensor), width="stretch")

    with tabs[3]:
        st.subheader("Fusion Quality")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Fused object count", fusion_metrics["total_fused_objects"])
        col2.metric("Fusion success rate", f"{fusion_metrics['fusion_success_rate']:.2f}%")
        col3.metric("Anomaly count", fusion_metrics["fusion_anomaly_count"])
        col4.metric("Average sync delta", f"{fusion_metrics['average_sync_delta_ms']:.2f} ms")

        chart_col1, chart_col2 = st.columns(2)
        chart_col1.plotly_chart(fused_object_count_over_time(data.fused_stream), width="stretch")
        chart_col2.plotly_chart(confidence_distribution(data.fused_stream, "fusion_confidence", "Fusion confidence distribution"), width="stretch")
        chart_col3, chart_col4 = st.columns(2)
        chart_col3.plotly_chart(fusion_status_breakdown(data.fused_stream), width="stretch")
        chart_col4.plotly_chart(sync_delta_distribution(data.fused_stream), width="stretch")

    with tabs[4]:
        st.subheader("Fused Object Stream")
        if data.fused_stream.empty:
            st.info("No fused stream evidence found. Run the fallback fusion pipeline first.")
        else:
            status_options = sorted(data.fused_stream["fusion_status"].dropna().unique().tolist())
            selected_status = st.multiselect("Filter by fusion status", status_options, default=status_options)
            anomaly_filter = st.selectbox("Filter by anomaly", ["All", "Anomalies only", "No anomalies"])

            stream_view = data.fused_stream[data.fused_stream["fusion_status"].isin(selected_status)]
            anomaly_series = stream_view["anomaly_detected"].astype(str).str.lower().isin({"true", "1", "yes"})
            if anomaly_filter == "Anomalies only":
                stream_view = stream_view[anomaly_series]
            elif anomaly_filter == "No anomalies":
                stream_view = stream_view[~anomaly_series]

            st.dataframe(stream_view, width="stretch", hide_index=True)
            release_blocking = stream_view[
                stream_view["anomaly_detected"].astype(str).str.lower().isin({"true", "1", "yes"})
                | stream_view["fusion_status"].astype(str).str.lower().isin({"rejected"})
            ]
            st.markdown("**Release-blocking anomalies**")
            st.dataframe(release_blocking, width="stretch", hide_index=True)

    with tabs[5]:
        st.subheader("Defect Governance")
        col1, col2 = st.columns(2)
        col1.plotly_chart(defects_by_field(data.defects, "severity", "Defects by severity"), width="stretch")
        col2.plotly_chart(defects_by_field(data.defects, "status", "Defects by status"), width="stretch")
        st.markdown("**Defect lifecycle model:** Open -> In Progress -> Resolved -> Verified -> Closed")

        if not data.defects.empty:
            open_defects = data.defects[
                data.defects["status"].astype(str).str.lower().isin({"open", "in progress", "resolved"})
            ]
            release_blockers = data.defects[
                data.defects["release_blocker"].astype(str).str.lower().isin({"true", "1", "yes"})
            ]
            st.markdown("**Release-blocking defects**")
            st.dataframe(release_blockers, width="stretch", hide_index=True)
            st.markdown("**Open defects**")
            st.dataframe(open_defects, width="stretch", hide_index=True)
        else:
            st.info("No defect records found.")

    with tabs[6]:
        st.subheader("Verification Evidence")
        col1, col2 = st.columns([1, 2])
        col1.plotly_chart(tests_by_result(data.test_results), width="stretch")

        mapping_columns = [column for column in ["test_id", "test_name", "linked_requirement", "result", "evidence"] if column in data.test_results.columns]
        col2.dataframe(data.test_results[mapping_columns], width="stretch", hide_index=True)

        failed_tests = data.test_results[
            ~data.test_results.get("result", pd.Series(dtype=str)).astype(str).str.lower().isin({"pass", "passed"})
        ] if not data.test_results.empty else pd.DataFrame()
        st.markdown("**Failed test details**")
        st.dataframe(failed_tests, width="stretch", hide_index=True)

        missing_evidence = [
            "verification-summary.md" if not verification_summary_complete else "",
            "interface-control-document.md" if not interface_document_complete else "",
            "release-readiness-checklist.md" if not checklist_complete else "",
        ]
        missing_evidence = [item for item in missing_evidence if item]
        st.markdown("**Missing evidence items**")
        if missing_evidence:
            for item in missing_evidence:
                st.write(f"- {item}")
        else:
            st.write("No missing mandatory evidence items.")

    with tabs[7]:
        st.subheader("Configuration Baseline")
        baseline_frame = pd.DataFrame(
            [{"Baseline item": key, "Value": value} for key, value in data.configuration_baseline.items()]
        )
        st.dataframe(baseline_frame, width="stretch", hide_index=True)
        st.metric(
            "Baseline completeness",
            "Complete" if baseline_status["complete"] else "Incomplete",
            f"{baseline_status['present_count']} / {baseline_status['required_count']} fields",
        )
        if baseline_status["missing"]:
            st.write("Missing baseline fields: " + ", ".join(baseline_status["missing"]))

    with tabs[8]:
        st.subheader("Release Readiness Gate")
        render_release_gate(gate, defect_summary)

    with tabs[9]:
        st.subheader("Auto-generated Release Report")
        report_markdown = build_release_report(
            sensor_metrics=sensor_metrics,
            defect_summary=defect_summary,
            test_summary=test_summary,
            gate=gate,
            defects=data.defects,
            test_results=data.test_results,
            configuration_baseline=data.configuration_baseline,
            fusion_metrics=fusion_metrics,
        )
        if st.button("Generate Markdown release report"):
            output_path = write_release_report(report_markdown, REPORT_OUTPUT)
            st.success(f"Generated report: {output_path}")
        st.download_button(
            "Download current report preview",
            data=report_markdown,
            file_name="release_readiness_report.md",
            mime="text/markdown",
        )
        st.code(report_markdown, language="markdown")


if __name__ == "__main__":
    main()
