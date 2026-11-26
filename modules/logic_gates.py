"""Module B: interactive classical logic-gate explorer."""
from itertools import product

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from core.circuitjs_proxy import set_gate_state
from modules.common import start_proxy

# name -> (boolean expression, function of inputs a, b)
GATES = {
    "NOT":  ("Y = ¬A",      lambda a, b: 1 - a),
    "AND":  ("Y = A · B",   lambda a, b: a & b),
    "OR":   ("Y = A + B",   lambda a, b: a | b),
    "NAND": ("Y = ¬(A · B)", lambda a, b: 1 - (a & b)),
    "NOR":  ("Y = ¬(A + B)", lambda a, b: 1 - (a | b)),
    "XOR":  ("Y = A ⊕ B",   lambda a, b: a ^ b),
}

# Gates with a live transistor circuit in assets/gate_sim.html (XOR has none yet),
# and the iframe height each one needs.
SIM_HEIGHTS = {"NOT": 730, "AND": 790, "OR": 790, "NAND": 790, "NOR": 790}

INPUT_PAIRS = list(product((0, 1), repeat=2))


def gate_output(gate: str, a: int, b: int = 0) -> int:
    """Binary output of `gate` (b is ignored by NOT)."""
    return GATES[gate][1](int(bool(a)), int(bool(b)))


def _truth_table(gate: str, a: int, b: int) -> pd.DataFrame:
    """Truth table of `gate`, with the row matching the current inputs marked."""
    if gate == "NOT":
        rows = [{"A": x, "Output": gate_output(gate, x)} for x in (0, 1)]
        current = [x == a for x in (0, 1)]
    else:
        rows = [{"A": x, "B": y, "Output": gate_output(gate, x, y)} for x, y in INPUT_PAIRS]
        current = [(x, y) == (a, b) for x, y in INPUT_PAIRS]
    table = pd.DataFrame(rows)
    table["Selected input"] = ["← current" if c else "" for c in current]
    return table


def _render_gate_simulator(gate: str, a: int, b: int) -> None:
    """Show the live transistor circuit; the page polls the state published here."""
    base_url = start_proxy()
    if base_url:
        set_gate_state(gate, a, b)
        components.iframe(f"{base_url}/gate_sim.html", height=SIM_HEIGHTS[gate], scrolling=False)


def show_logic_gates() -> None:
    st.header("Module B: Logic Gates")
    st.write(
        "Explore how classical logic gates transform binary inputs into outputs. "
        "Change the inputs, choose a gate, and compare the result with its truth table."
    )

    gate = st.selectbox("Choose a gate", list(GATES))
    single_input = gate == "NOT"

    input_col, output_col = st.columns(2)
    with input_col:
        st.subheader("Inputs")
        a = int(st.toggle("Input A", key="logic_input_a"))
        if single_input:
            b = 0
            st.caption("NOT uses only input A.")
        else:
            b = int(st.toggle("Input B", key="logic_input_b"))

    result = gate_output(gate, a, b)
    with output_col:
        st.subheader("Output")
        st.metric("Current output", result, help="0 = LOW, 1 = HIGH")
        inputs = f"A = {a}" if single_input else f"A = {a}  ·  B = {b}"
        st.caption(f"{inputs}  ·  {gate} output = {result}")

    st.markdown(f"### Boolean expression: `{GATES[gate][0]}`")

    if gate in SIM_HEIGHTS:
        _render_gate_simulator(gate, a, b)
    elif gate == "XOR":
        st.info(
            "XOR is included here as a classical logic operation. Its transistor-level "
            "implementation is more involved than the simpler gates, so this module "
            "focuses on its Boolean behaviour rather than a separate Falstad circuit."
        )
        st.markdown("#### The bridge to quantum computing")
        st.write(
            "In Module C, you'll meet CNOT (controlled-NOT). For computational-basis "
            "inputs, its target output follows the same XOR relationship: "
            "the target flips when the control is 1. Unlike a classical XOR gate, "
            "CNOT can also act on superpositions and create entanglement."
        )
        st.latex(r"|a,b\rangle \longmapsto |a,\,b\oplus a\rangle")
        st.button(
            "Explore CNOT in Module C →",
            key="xor_to_quantum_button",
            type="primary",
            on_click=lambda: st.session_state.update(
                selected_module="C — Quantum Simulator"
            ),
        )

    st.subheader(f"{gate} truth table")
    st.dataframe(_truth_table(gate, a, b), hide_index=True, use_container_width=True)

    with st.expander("Compare all six gates"):
        comparison = pd.DataFrame(
            [
                {"A": x, "B": y, "NOT A": gate_output("NOT", x),
                 **{name: gate_output(name, x, y) for name in GATES if name != "NOT"}}
                for x, y in INPUT_PAIRS
            ]
        )
        st.dataframe(comparison, hide_index=True, use_container_width=True)
