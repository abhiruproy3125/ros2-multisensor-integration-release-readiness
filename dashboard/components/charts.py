"""Plotly chart helpers for the Streamlit dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px


def latency_trend(processed_sensor: pd.DataFrame):
    frame = processed_sensor.copy()
    if frame.empty:
        return px.line(title="Message latency trend")
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], errors="coerce")
    frame["latency_ms"] = pd.to_numeric(frame["latency_ms"], errors="coerce")
    return px.line(frame, x="timestamp", y="latency_ms", color="sensor_id", markers=True, title="Message latency trend")


def valid_invalid_bar(valid_messages: int, invalid_messages: int):
    frame = pd.DataFrame(
        {"Message status": ["Valid", "Invalid"], "Count": [valid_messages, invalid_messages]}
    )
    return px.bar(frame, x="Message status", y="Count", color="Message status", title="Valid vs invalid messages")


def signal_quality_distribution(sample_sensor: pd.DataFrame):
    frame = sample_sensor.copy()
    if frame.empty:
        return px.histogram(title="Signal quality distribution")
    frame["signal_quality"] = pd.to_numeric(frame["signal_quality"], errors="coerce")
    return px.histogram(frame, x="signal_quality", nbins=20, title="Signal quality distribution")


def confidence_distribution(frame: pd.DataFrame, confidence_column: str, title: str):
    if frame.empty or confidence_column not in frame.columns:
        return px.histogram(title=title)
    chart_frame = frame.copy()
    chart_frame[confidence_column] = pd.to_numeric(chart_frame[confidence_column], errors="coerce")
    return px.histogram(chart_frame, x=confidence_column, nbins=20, title=title)


def fused_object_count_over_time(fused_stream: pd.DataFrame):
    if fused_stream.empty:
        return px.line(title="Fused object count over time")
    frame = fused_stream.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], errors="coerce")
    frame = frame.dropna(subset=["timestamp"])
    frame["time_bucket"] = frame["timestamp"].dt.floor("s")
    counts = frame.groupby("time_bucket").size().reset_index(name="Fused objects")
    return px.line(counts, x="time_bucket", y="Fused objects", markers=True, title="Fused object count over time")


def fusion_status_breakdown(fused_stream: pd.DataFrame):
    if fused_stream.empty or "fusion_status" not in fused_stream.columns:
        return px.bar(title="Fusion status breakdown")
    counts = fused_stream["fusion_status"].fillna("Unknown").value_counts().reset_index()
    counts.columns = ["Fusion status", "Count"]
    return px.bar(counts, x="Fusion status", y="Count", color="Fusion status", title="Fusion status breakdown")


def sync_delta_distribution(fused_stream: pd.DataFrame):
    if fused_stream.empty or "sync_delta_ms" not in fused_stream.columns:
        return px.box(title="Timestamp synchronisation quality")
    frame = fused_stream.copy()
    frame["sync_delta_ms"] = pd.to_numeric(frame["sync_delta_ms"], errors="coerce")
    return px.box(frame, y="sync_delta_ms", points="all", title="Timestamp synchronisation quality")


def defects_by_field(defects: pd.DataFrame, field: str, title: str):
    if defects.empty or field not in defects.columns:
        return px.bar(title=title)
    counts = defects[field].fillna("Unknown").value_counts().reset_index()
    counts.columns = [field, "Count"]
    return px.bar(counts, x=field, y="Count", color=field, title=title)


def tests_by_result(test_results: pd.DataFrame):
    if test_results.empty or "result" not in test_results.columns:
        return px.pie(title="Test results")
    counts = test_results["result"].fillna("Unknown").value_counts().reset_index()
    counts.columns = ["Result", "Count"]
    return px.pie(counts, names="Result", values="Count", title="Test results by outcome")
