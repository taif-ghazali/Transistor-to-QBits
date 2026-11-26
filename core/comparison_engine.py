"""Helpers for Module D: classical NOT vs quantum X, with a simple noise model."""
from __future__ import annotations

from math import erfc, sqrt

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

VCC = 5.0
THRESHOLD = VCC / 2  # logic threshold; the noise margin is VCC/2 on either side
VOLTS_PER_NOISE = 10.0  # illustrative scaling: noise level 25% -> sigma = 2.5 V = one noise margin


def classical_not(bit: int) -> int:
    """Ideal transistor NOT gate (inverter)."""
    return 1 - int(bit)


def sigma_from_level(level: float) -> float:
    """Classical noise standard deviation (volts) for a 0..1 noise level."""
    return level * VOLTS_PER_NOISE


def classical_samples(bit: int, sigma: float, n: int = 200, seed: int = 7):
    """Noisy inverter output Vout = Videal + n(t), and the bits read back by a threshold.

    Returns (vout, read_bits, expected_bit).
    """
    expected = classical_not(bit)
    v_ideal = VCC if expected == 1 else 0.0
    rng = np.random.default_rng(seed)
    vout = v_ideal + rng.normal(0.0, sigma, n)
    read_bits = (vout > THRESHOLD).astype(int)
    return vout, read_bits, expected


def classical_error_probability(sigma: float) -> float:
    """Exact probability that Gaussian noise pushes Vout across the threshold."""
    if sigma <= 0:
        return 0.0
    return 0.5 * erfc(THRESHOLD / (sigma * sqrt(2)))


def quantum_circuit(bit: int, gate: str) -> QuantumCircuit:
    """Prepare |bit>, then apply X or H."""
    gate = gate.upper()
    if gate not in {"X", "H"}:
        raise ValueError(f"Unsupported gate: {gate!r}")
    qc = QuantumCircuit(1)
    if int(bit) == 1:
        qc.x(0)
    getattr(qc, gate.lower())(0)
    return qc


def quantum_probabilities(bit: int, gate: str, flip_p: float = 0.0) -> tuple[float, float]:
    """P(0), P(1) after the gate, with a bit-flip channel of probability flip_p before measurement."""
    state = DensityMatrix.from_instruction(quantum_circuit(bit, gate))
    if flip_p > 0:
        eye = np.eye(2)
        x = np.array([[0, 1], [1, 0]])
        state = state.evolve(Kraus([sqrt(1 - flip_p) * eye, sqrt(flip_p) * x]))
    p = state.probabilities()
    return float(p[0]), float(p[1])


def quantum_counts(bit: int, gate: str, flip_p: float = 0.0, shots: int = 1000, seed: int = 11):
    """Sampled measurement counts as {'0': n0, '1': n1}."""
    p0, p1 = quantum_probabilities(bit, gate, flip_p)
    rng = np.random.default_rng(seed)
    n1 = int(rng.binomial(shots, min(max(p1, 0.0), 1.0)))
    return {"0": shots - n1, "1": n1}
