from core.comparison_engine import (
    classical_error_probability,
    classical_not,
    classical_samples,
    quantum_counts,
)


def test_x_matches_classical_not():
    for bit in (0, 1):
        counts = quantum_counts(bit, "X")
        assert counts[str(classical_not(bit))] == 1000


def test_h_is_random():
    counts = quantum_counts(0, "H", shots=10000)
    assert 4500 < counts["0"] < 5500


def test_bit_flip_rate():
    counts = quantum_counts(0, "X", flip_p=0.2, shots=10000)
    assert 0.17 < counts["0"] / 10000 < 0.23


def test_small_classical_noise_is_ignored():
    _, read_bits, expected = classical_samples(1, sigma=0.5)
    assert (read_bits == expected).all()
    assert classical_error_probability(0.5) < 1e-6
