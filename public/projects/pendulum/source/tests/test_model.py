import numpy as np

from main import create_random_parameters
from pendulum.model import NpendulumModel, PendulumParameters


def test_randomized_lengths_are_positive_and_reproducible():
    first = create_random_parameters(8, np.random.default_rng(7))
    second = create_random_parameters(8, np.random.default_rng(7))
    assert np.all((first.lengths >= 0.65) & (first.lengths <= 1.35))
    assert np.allclose(first.lengths, second.lengths)


def test_single_pendulum_matches_known_equation():
    model = NpendulumModel(PendulumParameters([2.0], [1.5], 9.81))
    theta = np.array([0.4])
    omega = np.array([0.0])
    assert np.allclose(model.accelerations(theta, omega), [-9.81 / 1.5 * np.sin(0.4)])


def test_double_pendulum_terms_are_symmetric_and_expected_at_rest():
    model = NpendulumModel(PendulumParameters([1.0, 1.0], [1.0, 1.0]))
    A, V, G = model.terms(np.array([0.0, 0.0]), np.zeros(2))
    assert np.allclose(A, [[2.0, 1.0], [1.0, 1.0]])
    assert np.allclose(V, 0.0)
    assert np.allclose(G, 0.0)


def test_triple_pendulum_shapes_and_energy_conservation():
    model = NpendulumModel(PendulumParameters([1.0, 1.2, 0.8], [1.0, 0.9, 1.1]))
    from pendulum.integrator import integrate

    state = np.array([0.2, -0.1, 0.15, 0.0, 0.1, -0.05])
    result = integrate(model, state, duration=5.0, samples=300)
    assert result.success and result.y.shape == (6, 300)
    energies = np.array([model.energy(result.y[:, i]) for i in range(result.y.shape[1])])
    assert np.ptp(energies) < 2e-6
