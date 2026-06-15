"""Streamlit rendering helpers for release-gate evidence."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.scoring import ReleaseGateResult


def render_release_gate(gate: ReleaseGateResult, defect_summary: dict[str, int] | None = None) -> None:
    if gate.status == "Go":
        st.success("Go: all mandatory release-readiness criteria are satisfied.")
    elif gate.status == "Go with Risk":
        st.warning("Go with Risk: no hard blockers were found, but readiness evidence requires review.")
    else:
        st.error("No-Go: release-blocking criteria failed.")

    if defect_summary is not None:
        col1, col2, col3 = st.columns(3)
        col1.metric("Open Critical defects", defect_summary["open_critical_defects"])
        col2.metric("Release-blocking defects", defect_summary["release_blocking_defects"])
        col3.metric("Open defects", defect_summary["open_defects"])

    checklist = pd.DataFrame(
        [{"Criterion": name, "Status": "Pass" if passed else "Fail"} for name, passed in gate.conditions.items()]
    )
    st.dataframe(checklist, width="stretch", hide_index=True)

    if gate.reasons:
        st.markdown("**Readiness gaps**")
        for reason in gate.reasons:
            st.write(f"- {reason}")
