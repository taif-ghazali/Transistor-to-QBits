"""Unit tests for the single-qubit quantum engine."""

import pytest

from core.quantum_engine import analyze_single_qubit, format_complex


def test_initial_zero_state_is_deterministic():
    _, state, probabilities = analyze_single_qubit("|0⟩", [])
    assert list(state.data) == [1 + 0j, 0 + 0j]
    assert probabilities == (1.0, 0.0)


def test_hadamard_creates_equal_computational_probabilities():
    _, _, probabilities = analyze_single_qubit("|0⟩", ["H"])
    assert probabilities == pytest.approx((0.5, 0.5))


def test_two_x_gates_restore_the_initial_state():
    _, _, probabilities = analyze_single_qubit("|0⟩", ["X", "X"])
    assert probabilities == pytest.approx((1.0, 0.0))


def test_z_gate_preserves_computational_probabilities_of_plus_state():
    _, _, probabilities = analyze_single_qubit("|0⟩", ["H", "Z"])
    assert probabilities == pytest.approx((0.5, 0.5))


def test_format_complex_suppresses_tiny_rounding_noise():
    assert format_complex(1 + 1e-8j) == "1.000"
    assert format_complex(-0.5j) == "-0.500i"
