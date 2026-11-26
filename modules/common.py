"""Helpers shared by the simulator modules."""
from __future__ import annotations

import streamlit as st

from core.circuitjs_proxy import PORT, start_circuitjs_proxy


def start_proxy() -> str | None:
    """Start the local CircuitJS server; show an error and return None if it fails."""
    try:
        return start_circuitjs_proxy()
    except OSError as exc:
        st.error(
            f"Could not start the local CircuitJS server on port {PORT}. "
            "Close the other process using that port and rerun the app."
        )
        st.exception(exc)
        return None
