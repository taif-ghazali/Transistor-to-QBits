"""Module D: a gentle classical-versus-quantum conclusion."""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

plt.rcParams.update({
    "figure.facecolor": "#002A1B", "axes.facecolor": "#06382A", "savefig.facecolor": "#002A1B",
    "axes.edgecolor": "#1E6A4A", "axes.labelcolor": "#EEF8F1", "text.color": "#EEF8F1",
    "xtick.color": "#9FCDB3", "ytick.color": "#9FCDB3", "grid.color": "#2E8A62",
    "legend.facecolor": "#06382A", "legend.edgecolor": "#1E6A4A",
    "axes.prop_cycle": plt.cycler(color=["#C8F54A", "#6EE7B7", "#FDE047", "#FF9A7A"]),
})


_PANEL_STYLE = """<div style="box-sizing:border-box;border:1px solid #1E6A4A;border-radius:12px;padding:20px 18px;min-height:350px;height:350px;display:flex;flex-direction:column;justify-content:space-between;text-align:center;background:#06382A;">"""


def _classical_panel() -> None:
    st.markdown("### Classical circuit")
    st.caption("A bit is either 0 or 1.")
    bit = st.radio(
        "Choose the input bit",
        [0, 1],
        horizontal=True,
        key="comparison_classical_input",
    )
    output = 1 - bit
    st.markdown(
        f"""{_PANEL_STYLE}<div><div style="font-size:12px;opacity:.7;letter-spacing:.04em;">INPUT</div><div style="font-size:38px;font-weight:700;margin:4px 0 12px;">{bit}</div></div><div style="font-size:24px;">↓</div><div style="font-size:16px;font-weight:650;border:1px solid #1E6A4A;border-radius:8px;padding:12px;">NOT gate</div><div style="font-size:24px;">↓</div><div><div style="font-size:12px;opacity:.7;letter-spacing:.04em;">OUTPUT</div><div style="font-size:38px;font-weight:700;margin:4px 0;">{output}</div></div></div>""",
        unsafe_allow_html=True,
    )
    st.success(f"NOT({bit}) = {output}. The bit is flipped.")


def _quantum_panel() -> None:
    st.markdown("### Quantum circuit")
    st.caption("A qubit can also be in a superposition.")
    state_name = st.radio(
        "Choose the input state",
        ["|0⟩", "|1⟩", "|+⟩"],
        horizontal=True,
        key="comparison_quantum_input",
        help="|+⟩ = (|0⟩ + |1⟩) / √2",
    )
    if state_name == "|0⟩":
        input_state = "|0⟩"
        output_state = "|1⟩"
        explanation = "A computational-basis measurement gives 1 with 100% probability."
        probabilities = (0, 100)
    elif state_name == "|1⟩":
        input_state = "|1⟩"
        output_state = "|0⟩"
        explanation = "A computational-basis measurement gives 0 with 100% probability."
        probabilities = (100, 0)
    else:
        input_state = "|+⟩ = (|0⟩ + |1⟩) / √2"
        output_state = "|+⟩"
        explanation = (
            "X leaves |+⟩ unchanged. A computational-basis measurement gives "
            "0 or 1 with 50% probability each."
        )
        probabilities = (50, 50)

    st.markdown(
        f"""{_PANEL_STYLE}<div><div style="font-size:12px;opacity:.7;letter-spacing:.04em;">INPUT STATE</div><div style="font-size:27px;font-weight:650;margin:8px 0 12px;">{input_state}</div></div><div style="font-size:24px;">↓</div><div style="font-size:16px;font-weight:650;border:1px solid #1E6A4A;border-radius:8px;padding:12px;">X gate</div><div style="font-size:24px;">↓</div><div><div style="font-size:12px;opacity:.7;letter-spacing:.04em;">OUTPUT STATE</div><div style="font-size:27px;font-weight:650;margin:4px 0;">{output_state}</div></div></div>""",
        unsafe_allow_html=True,
    )
    st.info(explanation)
    c0, c1 = st.columns(2)
    with c0:
        st.metric("P(measure 0)", f"{probabilities[0]}%")
    with c1:
        st.metric("P(measure 1)", f"{probabilities[1]}%")


def _noise_lab() -> None:
    st.markdown(
        "Classical circuits can misread a noisy voltage. Quantum systems can suffer bit errors, "
        "phase errors, and loss of coherence. The slider lets you explore simplified models of both."
    )
    noise_percent = st.slider(
        "Noise strength",
        min_value=0,
        max_value=50,
        value=10,
        step=1,
        format="%d%%",
        key="comparison_noise_strength",
        help=(
            "Illustrative probability/strength for this teaching model. The classical and quantum "
            "sides use different simplified models, so the same percentage is not the same physical quantity."
        ),
    )
    p = noise_percent / 100.0
    st.caption(
        f"Noise setting: {noise_percent}%. This is a teaching parameter, not a calibrated measurement "
        "of real transistor or quantum hardware."
    )

    with st.expander("The equations behind the models", expanded=False):
        st.markdown(
            r"""
            **1. Classical voltage noise**

            A useful first model is an ideal output plus an unwanted disturbance:

            $$V_{out}(t)=V_{ideal}(t)+n(t),\qquad n(t)\sim\mathcal{N}(0,\sigma^2)$$

            A digital receiver compares the voltage with a logic threshold $V_{th}$. Noise causes an error
            when the disturbed voltage crosses that threshold. Real error rates depend on the signal's
            noise margin, the noise distribution, timing, temperature, and circuit design.

            **2. Quantum bit-flip channel**

            With probability $p$, an unwanted $X$ operation occurs; otherwise the state is unchanged:

            $$\rho'=(1-p)\rho+pX\rho X,\qquad X=\begin{pmatrix}0&1\\1&0\end{pmatrix}$$

            **3. Quantum phase-flip channel**

            $$\rho'=(1-p)\rho+pZ\rho Z,\qquad Z=\begin{pmatrix}1&0\\0&-1\end{pmatrix}$$

            The phase flip leaves $|0\rangle$ and $|1\rangle$ unchanged apart from a global sign where applicable,
            but it changes $|+\rangle=(|0\rangle+|1\rangle)/\sqrt2$ into $|-\rangle=(|0\rangle-|1\rangle)/\sqrt2$.
            This is why checking only computational-basis outcomes can miss phase errors.

            **4. Depolarizing channel**

            In this simplified model, an error occurs with probability $p$, and the error is
            equally likely to be $X$, $Y$, or $Z$:

            $$\\rho'=(1-p)\\rho+\\frac{p}{3}(X\\rho X+Y\\rho Y+Z\\rho Z)$$

            **5. Decoherence (coherence decay)**

            A common simplified model is $C(t)=e^{-t/T_2}$, where $T_2$ is the coherence time. As time passes,
            phase relationships fade. This is a different effect from a single discrete bit flip.
            """
        )

    classical, quantum = st.columns(2, gap="large")
    with classical:
        st.markdown("#### Classical switching")
        st.caption("A disturbed voltage can cross the receiver's logic threshold.")
        classical_input = st.selectbox(
            "Input bit", [0, 1], index=1, key="comparison_noise_classical_input"
        )
        ideal_output = 1 - classical_input
        classical_data = pd.DataFrame(
            {
                "Outcome": [f"Correct output ({ideal_output})", f"Wrong output ({classical_input})"],
                "Probability (%)": [100 * (1 - p), 100 * p],
            }
        )
        st.bar_chart(classical_data, x="Outcome", y="Probability (%)", height=220)
        st.metric("Modelled chance of a wrong bit", f"{noise_percent}%")
        st.caption(
            "For this bar chart, the slider directly sets the probability of an incorrect read. "
            "It is not derived from a particular transistor's voltage-noise spectrum."
        )

        # A conceptual noisy waveform: use the slider to increase the illustrative noise amplitude.
        rng = np.random.default_rng(7)
        t = np.linspace(0, 1, 500)
        ideal_voltage = np.where(t < 0.5, 0.2, 0.8)
        sigma = 0.0036 * noise_percent
        noisy_voltage = ideal_voltage + rng.normal(0, sigma, size=t.size)
        fig, ax = plt.subplots(figsize=(6.2, 2.6))
        ax.plot(t, ideal_voltage, label="Ideal signal", linewidth=2)
        ax.plot(t, noisy_voltage, label="Signal + noise", linewidth=1, alpha=0.8)
        ax.axhline(0.5, linestyle="--", linewidth=1.2, label="Logic threshold")
        ax.set(xlabel="Normalized time", ylabel="Normalized voltage", ylim=(-0.1, 1.1),
               title="Illustration: voltage noise around a logic level")
        ax.grid(alpha=0.2)
        ax.legend(fontsize=8, ncol=2)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with quantum:
        st.markdown("#### Quantum state")
        st.caption("Choose a noise channel and inspect the resulting measurement probabilities.")
        channel = st.selectbox(
            "Quantum noise type",
            ["Bit flip (X error)", "Phase flip (Z error)", "Depolarizing noise"],
            key="comparison_noise_quantum_channel",
            help="The selected channel is applied after the ideal X gate in the comparison above.",
        )
        q_input = st.selectbox(
            "State after the X gate", ["|0⟩", "|1⟩", "|+⟩"], index=2,
            key="comparison_noise_quantum_state",
        )
        basis = st.radio(
            "Measurement basis", ["Computational (Z)", "X basis"], horizontal=True,
            key="comparison_noise_quantum_basis",
        )

        if q_input in ("|0⟩", "|1⟩"):
            ideal_bit = 1 if q_input == "|0⟩" else 0
            if basis == "Computational (Z)":
                if channel == "Bit flip (X error)":
                    prob0 = p if ideal_bit == 1 else 1 - p
                elif channel == "Depolarizing noise":
                    flip_probability = 2 * p / 3
                    prob0 = flip_probability if ideal_bit == 1 else 1 - flip_probability
                else:
                    prob0 = 0.0 if ideal_bit == 1 else 1.0
            else:
                prob0 = 0.5
        else:
            if basis == "Computational (Z)":
                prob0 = 0.5
            elif channel == "Bit flip (X error)":
                prob0 = 1.0
            elif channel == "Phase flip (Z error)":
                prob0 = 1 - p
            else:
                prob0 = 1 - 2 * p / 3

        prob1 = 1 - prob0
        quantum_data = pd.DataFrame(
            {"Outcome": ["Measure 0 / +", "Measure 1 / −"],
             "Probability (%)": [100 * prob0, 100 * prob1]}
        )
        st.bar_chart(quantum_data, x="Outcome", y="Probability (%)", height=220)
        if channel == "Phase flip (Z error)" and q_input == "|+⟩" and basis == "X basis":
            st.metric("Chance of detecting |−⟩", f"{noise_percent}%")
            st.info(
                "In the Z basis, |+⟩ still gives 50:50 outcomes after a phase flip. In the X basis, "
                "the flip turns |+⟩ into |−⟩, so the error becomes visible."
            )
        elif channel == "Bit flip (X error)":
            st.metric("Bit-flip error probability", f"{noise_percent}%")
            st.caption("X exchanges |0⟩ and |1⟩, but leaves |+⟩ unchanged.")
        elif channel == "Phase flip (Z error)":
            st.metric("Phase-flip error probability", f"{noise_percent}%")
            st.caption("Z changes relative phase; it can be invisible to computational-basis measurements.")
        else:
            st.metric("Depolarizing channel strength", f"{noise_percent}%")
            st.caption("When an error occurs, this model chooses X, Y, or Z with equal probability.")

    st.markdown("#### How noise changes as its strength increases")
    strengths = np.linspace(0, 0.5, 101)
    fig, ax = plt.subplots(figsize=(8, 3.1))
    ax.plot(strengths * 100, strengths * 100, label="Bit/phase-flip error probability")
    ax.plot(strengths * 100, (2 * strengths / 3) * 100, label="Depolarizing Z-basis bit error (basis state)")
    ax.axvline(noise_percent, linestyle="--", linewidth=1.2, label=f"Current setting: {noise_percent}%")
    ax.set(xlabel="Noise setting (%)", ylabel="Modelled error probability (%)",
           title="Illustrative quantum-channel error rates", xlim=(0, 50), ylim=(0, 52))
    ax.grid(alpha=0.2)
    ax.legend(fontsize=8)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.markdown("#### Decoherence over time")
    st.markdown(r"""The simplified coherence envelope is $C(t)=e^{-t/T_2}$. The horizontal axis below is time measured in units of $T_2$, so the curve is illustrative rather than tied to a particular device.""")
    tau = np.linspace(0, 4, 200)
    coherence = np.exp(-tau)
    fig, ax = plt.subplots(figsize=(8, 2.7))
    ax.plot(tau, coherence, linewidth=2)
    ax.set(xlabel="Time / $T_2$", ylabel="Remaining coherence $C(t)$",
           title="Idealized loss of quantum coherence", xlim=(0, 4), ylim=(0, 1.05))
    ax.grid(alpha=0.2)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    with st.expander("Decoherence, depolarizing noise, and error correction"):
        st.markdown(
            "**Decoherence** is the loss of quantum coherence through interaction with the environment. "
            "**Depolarizing noise** is a simplified channel that mixes the state with random Pauli errors. "
            "**Quantum error correction** encodes logical information across multiple physical qubits and uses "
            "syndrome measurements to diagnose certain errors without directly measuring the encoded logical state. "
            "It adds overhead and cannot correct arbitrary errors perfectly. Classical voltage-threshold errors "
            "and quantum noise are analogous in that both can corrupt information, but their physical mechanisms differ."
        )


def show_comparison() -> None:
    st.title("Module D: Classical vs Quantum")
    st.markdown(
        "You've seen transistors switch, logic gates process bits, and quantum gates "
        "transform qubits. This final module brings those ideas together."
    )
    st.markdown(
        "The goal isn't to make quantum computing look mysterious. It's to see what "
        "stays familiar, and what changes when information is represented by a quantum state."
    )

    with st.container(border=True):
        st.subheader("1. The familiar operation: NOT vs X")
        st.markdown(
            "Both operations flip the computational basis values: 0 becomes 1 and 1 become 0. "
            "Try the classical bit and quantum state side by side."
        )
        classical, quantum = st.columns(2, gap="large")
        with classical:
            _classical_panel()
        with quantum:
            _quantum_panel()

    with st.container(border=True):
        st.subheader("2. When information gets noisy")
        st.markdown(
            "Move the slider to increase the noise strength. Compare a simplified classical bit-error "
            "model with quantum noise channels. The percentage is a teaching control, not a claim that "
            "voltage noise and quantum noise are the same physical process."
        )
        _noise_lab()

    st.subheader("3. What should you take away?")
    rows = [
        ("Information", "Bit: 0 or 1", "Qubit: a quantum state described by amplitudes"),
        ("Operation", "NOT flips the bit", "X flips |0⟩ and |1⟩; it also acts on superpositions"),
        ("Reading the output", "Read the bit value", "Measure the qubit to obtain a classical result"),
        ("Noise", "Voltage disturbance can cause a wrong logic level", "Bit flips, phase flips, and decoherence can affect quantum information"),
        ("Predictability", "Ideal NOT has a definite output", "Some quantum measurements are certain; others are probabilistic"),
    ]
    st.table(
        {
            "Concept": [row[0] for row in rows],
            "Classical": [row[1] for row in rows],
            "Quantum": [row[2] for row in rows],
        }
    )

    with st.container(border=True):
        st.subheader("4. The big idea")
        st.markdown(
            r"""
            For basis states, the analogy is direct:

            $$
            X|0\rangle=|1\rangle,\qquad X|1\rangle=|0\rangle
            $$

            But a qubit is not restricted to those two states. For the equal
            superposition $|+\rangle=(|0\rangle+|1\rangle)/\sqrt2$, the X gate
            leaves the state unchanged:

            $$
            X|+\rangle=|+\rangle
            $$

            **Takeaway:** classical and quantum circuits share useful ideas, but a qubit's
            amplitudes and phase give quantum operations behaviour that a classical bit
            does not have. Noise matters in both systems, but it affects them in different ways.
            """
        )

    st.caption(
        "Noise visualizations use simplified theoretical models to support learning. They are not a "
        "hardware-accurate transistor noise simulator or a full quantum noise simulator."
    )
