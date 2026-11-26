"""Module C: qubit foundations, Qiskit gates, and measurement tabs."""
from __future__ import annotations

from io import BytesIO

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from qiskit.visualization import plot_bloch_multivector

from core.quantum_engine import analyze_single_qubit, format_complex

GATE_INFO = {
    "X": {
        "name": "Pauli-X · bit flip",
        "description": "Swaps the computational basis states: |0⟩ becomes |1⟩ and |1⟩ becomes |0⟩.",
        "equation": r"X|0\rangle=|1\rangle,\qquad X|1\rangle=|0\rangle",
    },
    "H": {
        "name": "Hadamard · superposition",
        "description": "For a basis-state input, H creates an equal superposition. The relative phase matters for later gates.",
        "equation": r"H|0\rangle=\frac{|0\rangle+|1\rangle}{\sqrt{2}}",
    },
    "Z": {
        "name": "Pauli-Z · phase flip",
        "description": "Z changes the phase of the |1⟩ component. On |1⟩ alone the global phase does not change measurement probabilities, but relative phase can matter in a larger circuit.",
        "equation": r"Z|0\rangle=|0\rangle,\qquad Z|1\rangle=-|1\rangle",
    },
}


def _basis_state_card(label: str, vector: str, probability: str) -> None:
    st.markdown(
        f"""
        <div style="border:1px solid rgba(128,128,128,.32);border-radius:12px;
             padding:18px 20px;min-height:150px;background:rgba(128,128,128,.055);">
          <div style="font-size:13px;opacity:.72;margin-bottom:10px;">COMPUTATIONAL BASIS STATE</div>
          <div style="font-size:34px;font-weight:650;line-height:1.2;">{label}</div>
          <div style="font-family:ui-monospace,SFMono-Regular,Consolas,monospace;
                      font-size:14px;margin-top:12px;">Statevector: {vector}</div>
          <div style="font-size:13px;margin-top:8px;opacity:.8;">{probability}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _show_intro() -> None:
    st.subheader("Meet the qubit")
    st.markdown(
        "A **classical bit** stores one of two values: `0` or `1`. A **qubit** is "
        "described by probability amplitudes. Measurement in the computational "
        "basis returns a classical `0` or `1`."
    )
    zero, one = st.columns(2, gap="medium")
    with zero:
        _basis_state_card("|0⟩", "[1, 0]", "Measurement: 0 with 100% probability")
    with one:
        _basis_state_card("|1⟩", "[0, 1]", "Measurement: 1 with 100% probability")

    st.markdown("#### The key idea")
    st.markdown(
        r"""
        A general pure qubit state can be written as

        $$
        |\psi\rangle = \alpha|0\rangle + \beta|1\rangle,
        \qquad |\alpha|^2 + |\beta|^2 = 1
        $$

        Here, $\alpha$ and $\beta$ are **probability amplitudes**. Their squared
        magnitudes give the probabilities of measuring `0` and `1`. The amplitudes
        can also carry phase, which quantum gates can change.
        """
    )
    with st.container(border=True):
        st.markdown("**From transistors to qubits**")
        left, arrow, right = st.columns([2, 0.5, 2], vertical_alignment="center")
        with left:
            st.markdown("**Classical electronics**")
            st.caption("Transistor switching → bit → logic output")
        with arrow:
            st.markdown("## →")
        with right:
            st.markdown("**Quantum computing**")
            st.caption("Qubit → quantum gates → measurement")
    st.markdown("#### What will power the simulations?")
    st.markdown(
        "Module C uses **IBM Qiskit** to construct quantum circuits. In the next tab, "
        "apply gates and inspect the resulting statevector, probabilities, and circuit."
    )


def _show_gates() -> None:
    st.subheader("Single-qubit gate lab")
    st.write(
        "Choose a starting basis state, then apply X, H, or Z. Each operation is "
        "added to a real Qiskit circuit, and the statevector is recalculated from that circuit."
    )

    if "quantum_initial_state" not in st.session_state:
        st.session_state.quantum_initial_state = "|0⟩"
    if "quantum_gate_sequence" not in st.session_state:
        st.session_state.quantum_gate_sequence = []

    initial_state = st.radio(
        "Initial state",
        ["|0⟩", "|1⟩"],
        horizontal=True,
        key="quantum_initial_state",
        help="The circuit begins in |0⟩ by default. Choosing |1⟩ adds a preparation X gate.",
    )

    st.markdown("#### Apply a gate")
    gate_cols = st.columns(3, gap="medium")
    for column, gate in zip(gate_cols, ("X", "H", "Z")):
        with column:
            st.markdown(f"**{gate} gate**")
            st.caption(GATE_INFO[gate]["name"].split("·", 1)[1].strip().capitalize())
            if st.button(f"Apply {gate}", key=f"quantum_apply_{gate}", use_container_width=True):
                st.session_state.quantum_gate_sequence.append(gate)

    action_cols = st.columns([1, 1, 3])
    with action_cols[0]:
        if st.button("Undo last", key="quantum_undo", use_container_width=True,
                     disabled=not st.session_state.quantum_gate_sequence):
            st.session_state.quantum_gate_sequence.pop()
            st.rerun()
    with action_cols[1]:
        if st.button("Reset", key="quantum_reset", use_container_width=True):
            st.session_state.quantum_gate_sequence = []
            st.rerun()

    gates = list(st.session_state.quantum_gate_sequence)
    try:
        circuit, state, probabilities = analyze_single_qubit(initial_state, gates)
    except Exception as exc:  # Keep a useful UI error instead of crashing the full app.
        st.error(f"Qiskit could not simulate this circuit: {exc}")
        return

    st.markdown("#### Your circuit")
    st.caption(
        "The first X, if present, prepares the chosen |1⟩ initial state. The remaining "
        "gates are the operations you applied."
    )
    try:
        # Render to a tightly-cropped PNG instead of letting Streamlit stretch a
        # Matplotlib canvas. This keeps short circuits compact and lets longer
        # circuits grow naturally with the number of gates.
        circuit_bg = "#002A1B"
        circuit_style = {
            "backgroundcolor": circuit_bg,
            "textcolor": "#EEF8F1",
            "subtextcolor": "#9FCDB3",
            "linecolor": "#9FCDB3",
            "gatefacecolor": "#0B4A37",
            "gatetextcolor": "#FFFFFF",
            "gateedgecolor": "#C8F54A",
            "fontsize": 13,
            "subfontsize": 10,
            "dpi": 120,
        }
        figure = circuit.draw(
            output="mpl",
            style=circuit_style,
            fold=-1,
            scale=0.8,
        )
        figure.patch.set_facecolor(circuit_bg)
        figure.patch.set_alpha(1.0)
        for axis in figure.axes:
            axis.set_facecolor(circuit_bg)

        image_buffer = BytesIO()
        figure.savefig(
            image_buffer,
            format="png",
            dpi=120,
            bbox_inches="tight",
            pad_inches=0.16,
            facecolor=circuit_bg,
            edgecolor=circuit_bg,
            transparent=False,
        )
        plt.close(figure)
        image_buffer.seek(0)
        with st.container(border=True):
            # Intrinsic image dimensions are preserved: no full-column stretching.
            st.image(image_buffer.getvalue(), use_container_width=False)
    except Exception as exc:
        st.warning(
            "The graphical circuit drawer is unavailable, so the Qiskit text diagram is shown instead."
        )
        st.code(str(circuit.draw(output="text")), language="text")
        st.caption(f"Diagram fallback reason: {exc}")

    st.markdown("#### Resulting quantum state")
    amplitudes = state.data
    result_cols = st.columns(3, gap="medium")
    with result_cols[0]:
        st.metric("Probability of 0", f"{probabilities[0] * 100:.1f}%")
    with result_cols[1]:
        st.metric("Probability of 1", f"{probabilities[1] * 100:.1f}%")
    with result_cols[2]:
        st.metric("Gates applied", len(gates))
    state_cols = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    with state_cols[0]:
        st.markdown("**Statevector**")
        st.code(
            f"[{format_complex(amplitudes[0])}, {format_complex(amplitudes[1])}]",
            language="text",
        )
        st.caption(
            "The amplitudes determine the state. Their squared magnitudes give "
            "the measurement probabilities; their relative phase also matters."
        )
    with state_cols[1]:
        st.markdown("**Bloch sphere**")
        st.caption("The arrow shows the current pure-qubit state.")
        try:
            bloch_figure = plot_bloch_multivector(state, figsize=(4.2, 4.2), title="")
            bloch_figure.patch.set_facecolor("#002A1B")
            for axis in bloch_figure.axes:
                axis.set_facecolor("#002A1B")
                # Qiskit's default Bloch labels are dark, which makes |0> and
                # |1> nearly invisible on the app's dark theme. Recolour all
                # text artists, including the 3D pole annotations, explicitly.
                axis.title.set_color("#EEF8F1")
                axis.xaxis.label.set_color("#E5E7EB")
                axis.yaxis.label.set_color("#E5E7EB")
                axis.zaxis.label.set_color("#E5E7EB")
                axis.tick_params(colors="#D1D5DB")
                for artist in axis.get_children():
                    if hasattr(artist, "set_color") and hasattr(artist, "get_text"):
                        if artist.get_text().strip():
                            artist.set_color("#EEF8F1")
                            artist.set_fontsize(10)
            bloch_buffer = BytesIO()
            bloch_figure.savefig(
                bloch_buffer, format="png", dpi=110, bbox_inches="tight",
                pad_inches=0.08, facecolor="#002A1B"
            )
            plt.close(bloch_figure)
            bloch_buffer.seek(0)
            st.image(bloch_buffer.getvalue(), use_container_width=True)
        except Exception as exc:
            st.warning(f"Could not render the Bloch sphere: {exc}")
    st.caption("Probabilities are theoretical values calculated from the statevector, not sampled shot counts.")

    if gates:
        last_gate = gates[-1]
        with st.container(border=True):
            st.markdown(f"**Last operation: {GATE_INFO[last_gate]['name']}**")
            st.write(GATE_INFO[last_gate]["description"])
            st.latex(GATE_INFO[last_gate]["equation"])
    else:
        st.info("Choose X, H, or Z above to add your first gate to the circuit.")

    with st.expander("What do the amplitudes mean?"):
        st.write(
            "The statevector contains the complex amplitudes for |0⟩ and |1⟩. "
            "The squared magnitudes of those amplitudes give the probabilities shown above. "
            "Phase can change even when the immediate measurement probabilities do not."
        )



def _show_entanglement() -> None:
    """Introduce CNOT and let the user build a Bell state with Qiskit."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    st.subheader("Two-qubit lab: CNOT & entanglement")
    st.write(
        "CNOT (controlled-NOT) flips its target qubit only when its control qubit is "
        "in state |1⟩. By itself, CNOT does not always create entanglement. "
        "When the control is in a superposition, however, CNOT can correlate the two qubits "
        "in a genuinely quantum way."
    )

    st.markdown("#### How CNOT behaves")
    st.markdown(
        r"""
        For computational-basis inputs, CNOT maps

        $$
        |a,b\rangle \longrightarrow |a,\,b\oplus a\rangle
        $$

        The first qubit is the **control** and the second is the **target**. If the control
        is `0`, the target stays the same. If the control is `1`, the target flips.
        """
    )
    with st.expander("CNOT truth table"):
        st.table(
            {
                "Input": ["|00⟩", "|01⟩", "|10⟩", "|11⟩"],
                "Output": ["|00⟩", "|01⟩", "|11⟩", "|10⟩"],
                "What happened": [
                    "Control 0: no flip",
                    "Control 0: no flip",
                    "Control 1: target flips",
                    "Control 1: target flips",
                ],
            }
        )

    st.markdown("#### Build a Bell state")
    st.write(
        "Run the two operations in order: put qubit 0 into superposition with H, "
        "then use it to control a CNOT targeting qubit 1."
    )

    if "quantum_entanglement_sequence" not in st.session_state:
        st.session_state.quantum_entanglement_sequence = []

    controls = st.columns([1, 1, 1, 2], gap="medium")
    with controls[0]:
        if st.button("Apply H to q0", key="entangle_h", use_container_width=True):
            st.session_state.quantum_entanglement_sequence.append("H0")
            st.rerun()
    with controls[1]:
        if st.button("Apply CNOT", key="entangle_cnot", use_container_width=True):
            st.session_state.quantum_entanglement_sequence.append("CX01")
            st.rerun()
    with controls[2]:
        if st.button("Undo", key="entangle_undo", use_container_width=True,
                     disabled=not st.session_state.quantum_entanglement_sequence):
            st.session_state.quantum_entanglement_sequence.pop()
            st.rerun()
    with controls[3]:
        if st.button("Reset experiment", key="entangle_reset", use_container_width=True):
            st.session_state.quantum_entanglement_sequence = []
            st.rerun()

    operations = list(st.session_state.quantum_entanglement_sequence)
    circuit = QuantumCircuit(2, name="CNOT and entanglement")
    for operation in operations:
        if operation == "H0":
            circuit.h(0)
        elif operation == "CX01":
            circuit.cx(0, 1)

    state = Statevector.from_instruction(circuit)
    probabilities = state.probabilities()
    circuit_col, state_col = st.columns([1.1, 1], gap="large")
    with circuit_col:
        st.markdown("**Your two-qubit circuit**")
        try:
            fig = circuit.draw(
                output="mpl",
                fold=-1,
                scale=0.8,
                style={
                    "backgroundcolor": "#002A1B",
                    "textcolor": "#EEF8F1",
                    "subtextcolor": "#9FCDB3",
                    "linecolor": "#9FCDB3",
                    "gatefacecolor": "#0B4A37",
                    "gatetextcolor": "#FFFFFF",
                    "gateedgecolor": "#C8F54A",
                    "fontsize": 12,
                    "subfontsize": 10,
                    "dpi": 120,
                },
            )
            fig.patch.set_facecolor("#002A1B")
            buf = BytesIO()
            fig.savefig(
                buf, format="png", dpi=120, bbox_inches="tight", pad_inches=0.12,
                facecolor="#002A1B", edgecolor="#002A1B", transparent=False
            )
            plt.close(fig)
            buf.seek(0)
            with st.container(border=True):
                st.image(buf.getvalue(), use_container_width=False)
        except Exception:
            st.code(str(circuit.draw(output="text")), language="text")
        st.caption("Qiskit convention: q0 is the top wire in the circuit diagram.")
    with state_col:
        st.markdown("**Statevector**")
        amps = [format_complex(a) for a in state.data]
        st.code("[" + ", ".join(amps) + "]", language="text")
        st.markdown("**Computational-basis probabilities**")
        basis_labels = ["|00⟩", "|01⟩", "|10⟩", "|11⟩"]
        for label, probability in zip(basis_labels, probabilities):
            st.progress(float(probability), text=f"{label}: {probability * 100:.1f}%")

    st.markdown("#### What does the result mean?")
    if not operations:
        st.info("Start with |00⟩. Apply H to q0, then Apply CNOT to create the Bell state.")
    elif operations == ["H0"]:
        st.info(
            "The state is (|00⟩ + |01⟩)/√2 in Qiskit's displayed basis ordering. "
            "Qubit 0 is in superposition, while the target has not yet been flipped conditionally. "
            "Apply CNOT next."
        )
    else:
        # Check entanglement using the pure two-qubit separability criterion:
        # a pure 2x2 state is separable iff a00*a11 - a01*a10 = 0.
        a00, a01, a10, a11 = state.data
        entangled = abs(a00 * a11 - a01 * a10) > 1e-8
        if entangled:
            st.success("This state is entangled: it cannot be written as a product of two single-qubit states.")
            st.markdown(
                r"""
                For the sequence H(q0) → CNOT(q0, q1), the result is the Bell state

                $$
                |\Phi^+\rangle=\frac{|00\rangle+|11\rangle}{\sqrt{2}}
                $$

                Measuring in the computational basis gives `00` or `11`, each with 50% probability.
                The two outcomes are perfectly correlated. The quantum state is more than a classical
                random choice because its relative phase can be revealed by measurements in other bases.
                """
            )
            st.markdown("#### The real test: entanglement or classical correlation?")
            st.write(
                "A classical device could also choose `00` half the time and `11` half the time. "
                "So matching results in the computational (Z) basis are not enough, by themselves, "
                "to prove entanglement. Let's change the measurement basis and compare."
            )
            measurement_basis = st.radio(
                "Measure both qubits in",
                ["Z basis (computational)", "X basis (Hadamard)"],
                horizontal=True,
                key="entanglement_measurement_basis",
                help=(
                    "X-basis measurement is implemented by applying H to each qubit "
                    "before computational-basis measurement."
                ),
            )

            measurement_circuit = circuit.copy()
            if measurement_basis == "X basis (Hadamard)":
                measurement_circuit.h(0)
                measurement_circuit.h(1)
            measured_state = Statevector.from_instruction(measurement_circuit)
            bell_probabilities = measured_state.probabilities()
            # Compare against the state with its computational-basis coherence removed.
            # In Z, this classical mixture has the same probabilities as the quantum state;
            # in X, each computational basis component gives a uniform four-outcome distribution.
            mixture_probabilities = (
                tuple(float(value) for value in probabilities)
                if measurement_basis == "Z basis (computational)"
                else (0.25, 0.25, 0.25, 0.25)
            )
            canonical_bell = operations == ["H0", "CX01"]

            comparison_cols = st.columns(2, gap="large")
            labels = ["00", "01", "10", "11"]
            with comparison_cols[0]:
                st.markdown("**Bell state (quantum)**")
                for label, probability in zip(labels, bell_probabilities):
                    st.progress(
                        float(probability),
                        text=f"{label}: {probability * 100:.1f}%",
                    )
            with comparison_cols[1]:
                st.markdown("**Classical mixture**")
                for label, probability in zip(labels, mixture_probabilities):
                    st.progress(
                        float(probability),
                        text=f"{label}: {probability * 100:.1f}%",
                    )

            if measurement_basis == "Z basis (computational)":
                st.info(
                    "In the Z basis, the quantum state and its classical mixture have the "
                    "same outcome probabilities. This measurement alone cannot reveal the "
                    "coherence that distinguishes a quantum superposition from a classical mixture."
                )
            elif canonical_bell:
                st.success(
                    "Here is the difference: the Bell state still gives matching outcomes "
                    "(00 or 11), while the classical mixture gives all four outcomes with "
                    "25% probability each. The change of basis reveals correlations that the "
                    "classical mixture cannot reproduce."
                )
            else:
                st.write(
                    "The right-hand column is the classical mixture obtained by removing "
                    "coherence between computational-basis states. Compare its distribution "
                    "with the quantum result on the left. For the standard Bell-state sequence, "
                    "the quantum outcomes remain perfectly correlated in this basis."
                )

            with st.expander("Why does changing the basis reveal the difference?"):
                st.markdown(
                    r"""
                    An X-basis measurement is equivalent to applying a Hadamard gate to each
                    qubit and then measuring in the computational basis.

                    The Bell state $|\Phi^+\rangle$ is unchanged by $H\otimes H$, so its
                    outcomes remain correlated. A classical mixture has no coherent phase
                    between $|00\rangle$ and $|11\rangle$, so after the basis change its
                    four outcomes are equally likely.

                    **Important:** entanglement does not allow faster-than-light communication.
                    The correlations appear when measurement results are compared; they cannot
                    be used to send a controllable message instantaneously.
                    """
                )
        else:
            st.info(
                "This circuit's current output is not entangled. CNOT is an entangling-capable gate, "
                "but it does not entangle every possible input."
            )
    st.caption(
        "Statevector entries follow Qiskit's standard two-qubit basis ordering. "
        "Probabilities here are theoretical; sampled shot counts will be introduced in the Measurement tab."
    )



def _show_measurement() -> None:
    """Teach ideal measurement with sampled shots and state collapse."""
    st.subheader("Measurement lab: from amplitudes to outcomes")
    st.write(
        "Prepare a qubit, predict its measurement probabilities, then run simulated "
        "shots. The probabilities are theoretical; each shot produces one classical outcome."
    )

    if "measurement_initial_state" not in st.session_state:
        st.session_state.measurement_initial_state = "|0⟩"
    if "measurement_gate_sequence" not in st.session_state:
        st.session_state.measurement_gate_sequence = []
    if "measurement_shot_results" not in st.session_state:
        st.session_state.measurement_shot_results = None
    if "measurement_single_outcome" not in st.session_state:
        st.session_state.measurement_single_outcome = None
    if "measurement_collapsed_state" not in st.session_state:
        st.session_state.measurement_collapsed_state = None

    initial_state = st.radio(
        "Prepare the starting state",
        ["|0⟩", "|1⟩"],
        horizontal=True,
        key="measurement_initial_state",
        help="Choose the qubit's initial computational-basis state.",
    )

    st.markdown("#### Prepare the state")
    gate_cols = st.columns(3, gap="medium")
    for column, gate in zip(gate_cols, ("X", "H", "Z")):
        with column:
            if st.button(f"Apply {gate}", key=f"measurement_apply_{gate}", use_container_width=True):
                st.session_state.measurement_gate_sequence.append(gate)
                st.session_state.measurement_shot_results = None
                st.session_state.measurement_single_outcome = None
                st.session_state.measurement_collapsed_state = None
                st.rerun()

    action_cols = st.columns([1, 1, 2])
    with action_cols[0]:
        if st.button(
            "Undo last", key="measurement_undo",
            disabled=not st.session_state.measurement_gate_sequence,
            use_container_width=True,
        ):
            st.session_state.measurement_gate_sequence.pop()
            st.session_state.measurement_shot_results = None
            st.session_state.measurement_single_outcome = None
            st.session_state.measurement_collapsed_state = None
            st.rerun()
    with action_cols[1]:
        if st.button("Reset", key="measurement_reset", use_container_width=True):
            st.session_state.measurement_gate_sequence = []
            st.session_state.measurement_shot_results = None
            st.session_state.measurement_single_outcome = None
            st.session_state.measurement_collapsed_state = None
            st.rerun()

    gates = list(st.session_state.measurement_gate_sequence)
    try:
        circuit, state, probabilities = analyze_single_qubit(initial_state, gates)
    except Exception as exc:
        st.error(f"Qiskit could not prepare this state: {exc}")
        return

    amps = state.data
    p0, p1 = (float(probabilities[0]), float(probabilities[1]))
    st.markdown("#### Before measurement")
    state_cols = st.columns(3, gap="medium")
    with state_cols[0]:
        st.metric("P(0)", f"{p0 * 100:.1f}%")
    with state_cols[1]:
        st.metric("P(1)", f"{p1 * 100:.1f}%")
    with state_cols[2]:
        st.metric("Gates applied", len(gates))
    st.markdown("**Statevector**")
    st.code(f"[{format_complex(amps[0])}, {format_complex(amps[1])}]", language="text")
    st.caption(
        "These probabilities are calculated from the statevector. They predict long-run "
        "frequencies, not the exact result of a finite set of shots."
    )

    st.markdown("#### Run repeated measurements")
    shots = st.select_slider(
        "Number of shots",
        options=[10, 100, 1000, 10000],
        value=100,
        key="measurement_shots",
        help="Each shot independently samples an outcome from the prepared state's probabilities.",
    )
    if st.button("Measure", key="measurement_run_shots", type="primary"):
        samples = np.random.default_rng().choice(
            [0, 1], size=int(shots), p=[p0, p1]
        )
        counts = np.bincount(samples, minlength=2)
        st.session_state.measurement_shot_results = {
            "shots": int(shots),
            "counts": [int(counts[0]), int(counts[1])],
            "samples": [int(value) for value in samples],
            "probabilities": [p0, p1],
            "gates": gates.copy(),
            "initial_state": initial_state,
        }

    result = st.session_state.measurement_shot_results
    if result and result["gates"] == gates and result["initial_state"] == initial_state:
        c0, c1 = result["counts"]
        n = result["shots"]
        observed0, observed1 = c0 / n, c1 / n
        bars = st.columns(2, gap="large")
        with bars[0]:
            st.markdown("**Outcome 0**")
            st.metric("Count", f"{c0} / {n}", f"{observed0 * 100:.1f}% observed")
            st.progress(observed0)
            st.caption(f"Theory: {result['probabilities'][0] * 100:.1f}%")
        with bars[1]:
            st.markdown("**Outcome 1**")
            st.metric("Count", f"{c1} / {n}", f"{observed1 * 100:.1f}% observed")
            st.progress(observed1)
            st.caption(f"Theory: {result['probabilities'][1] * 100:.1f}%")
        if n <= 100:
            with st.expander("View individual shot outcomes"):
                st.code(" ".join(str(v) for v in result["samples"]), language="text")
        st.info(
            "The observed percentages may differ from theory because each shot is random. "
            "Increasing the number of shots generally makes the observed frequencies closer "
            "to the theoretical probabilities."
        )

    st.markdown("#### Does measurement change the state?")
    st.write(
        "An ideal computational-basis measurement returns one outcome. Afterward, the qubit "
        "is in the corresponding basis state, so an immediate second measurement in the same "
        "basis returns the same result with certainty."
    )
    measure_cols = st.columns(2, gap="medium")
    with measure_cols[0]:
        if st.button("Measure once", key="measurement_collapse_once", use_container_width=True):
            outcome = int(np.random.default_rng().choice([0, 1], p=[p0, p1]))
            st.session_state.measurement_single_outcome = outcome
            st.session_state.measurement_collapsed_state = outcome
            st.session_state.measurement_collapse_signature = (initial_state, tuple(gates))
    with measure_cols[1]:
        if st.button(
            "Measure again", key="measurement_collapse_again",
            disabled=(
                st.session_state.measurement_collapsed_state is None
                or st.session_state.get("measurement_collapse_signature") != (initial_state, tuple(gates))
            ),
            use_container_width=True,
        ):
            st.session_state.measurement_single_outcome = int(
                st.session_state.measurement_collapsed_state
            )

    if (
        st.session_state.measurement_collapsed_state is not None
        and st.session_state.get("measurement_collapse_signature") == (initial_state, tuple(gates))
    ):
        outcome = st.session_state.measurement_single_outcome
        st.success(f"Measured {outcome}. The post-measurement state is |{outcome}⟩.")
        st.latex(r"|"+str(outcome)+r"\rangle\longrightarrow |"+str(outcome)+r"\rangle")
        st.caption(
            "The second measurement uses the collapsed state, not the original superposition. "
            "Change the prepared state or press Reset to begin a new experiment."
        )

    with st.expander("What should I notice?"):
        st.markdown(
            r"""
            - For $|0\rangle$ or $|1\rangle$, the result is deterministic in the computational basis.
            - For $|+\rangle=(|0\rangle+|1\rangle)/\sqrt{2}$, the two outcomes each have 50% probability.
            - Measurement produces a classical result and, in this ideal model, leaves the qubit in the corresponding basis state.
            - A finite run can differ from the theoretical probabilities; more shots improve the estimate statistically.
            """
        )


def show_quantum() -> None:
    """Render Module C with Intro, Quantum Gates, CNOT & Entanglement, and Measurement tabs."""
    st.markdown(
        """
        <style>
        div[data-testid="stTabs"] div[data-baseweb="tab-list"] {
            display: grid !important;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            width: 100%;
            gap: 0.65rem;
        }
        div[data-testid="stTabs"] button[data-baseweb="tab"] {
            width: 100%;
            justify-content: center;
            white-space: nowrap;
            padding: 0.85rem 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.header("Module C: Quantum Simulator")
    st.write(
        "Move from the definite 0s and 1s of classical electronics to the states "
        "and operations used in quantum computing."
    )
    intro_tab, gates_tab, entanglement_tab, measurement_tab = st.tabs(
        ["01 · Intro", "02 · Quantum Gates", "03 · CNOT & Entanglement", "04 · Measurement"]
    )
    with intro_tab:
        _show_intro()
    with gates_tab:
        _show_gates()
    with entanglement_tab:
        _show_entanglement()
    with measurement_tab:
        _show_measurement()
