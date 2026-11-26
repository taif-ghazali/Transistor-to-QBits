"""Qiskit-backed helpers for Module C's single-qubit gate explorer."""
from __future__ import annotations

from collections.abc import Iterable

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

SUPPORTED_GATES = {"X", "H", "Z"}


def build_single_qubit_circuit(
    initial_state: str = "|0⟩", gates: Iterable[str] = ()
) -> QuantumCircuit:
    """Build a one-qubit circuit from a basis state and an ordered gate list."""
    if initial_state not in {"|0⟩", "|1⟩"}:
        raise ValueError("Initial state must be |0⟩ or |1⟩.")

    circuit = QuantumCircuit(1, name="Single-qubit experiment")
    if initial_state == "|1⟩":
        # Prepare |1> from Qiskit's default |0> initial state.
        circuit.x(0)

    for gate in gates:
        normalized_gate = str(gate).upper()
        if normalized_gate not in SUPPORTED_GATES:
            raise ValueError(f"Unsupported gate: {gate!r}")
        getattr(circuit, normalized_gate.lower())(0)

    return circuit


def analyze_single_qubit(
    initial_state: str = "|0⟩", gates: Iterable[str] = ()
) -> tuple[QuantumCircuit, Statevector, tuple[float, float]]:
    """Return the circuit, final statevector, and computational-basis probabilities."""
    circuit = build_single_qubit_circuit(initial_state, gates)
    state = Statevector.from_instruction(circuit)
    probabilities = state.probabilities()
    return circuit, state, (float(probabilities[0]), float(probabilities[1]))


def format_complex(value: complex, precision: int = 3) -> str:
    """Format a complex amplitude cleanly for display in the UI."""
    real = 0.0 if abs(value.real) < 10 ** (-precision) else value.real
    imag = 0.0 if abs(value.imag) < 10 ** (-precision) else value.imag
    if imag == 0:
        return f"{real:.{precision}f}"
    if real == 0:
        return f"{imag:.{precision}f}i"
    sign = "+" if imag >= 0 else "-"
    return f"{real:.{precision}f} {sign} {abs(imag):.{precision}f}i"
