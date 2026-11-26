"""Module A: transistor switching, shown through the live CircuitJS page."""
import streamlit as st
import streamlit.components.v1 as components

from modules.common import start_proxy


def show_transistor() -> None:
    st.header("Module A: Transistor Switching")
    st.write(
        "Explore how an NPN transistor controls current through an LED. "
        "The controls and electrical readings are connected to the live CircuitJS simulation."
    )
    base_url = start_proxy()
    if base_url:
        components.iframe(f"{base_url}/module_a.html", height=1500, scrolling=False)
