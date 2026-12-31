"""The generalized Lagrangian equations used by the simulator.

Angles are measured from the downward vertical.  The implementation mirrors
the notation in the derivation:

    A(theta) theta_ddot + V(theta, theta_dot) + G(theta) = 0.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PendulumParameters:
    masses: np.ndarray
    lengths: np.ndarray
    gravity: float = 9.81

    def __post_init__(self) -> None:
        masses = np.asarray(self.masses, dtype=float)
        lengths = np.asarray(self.lengths, dtype=float)
        if masses.ndim != 1 or lengths.ndim != 1 or len(masses) != len(lengths):
            raise ValueError("masses and lengths must be one-dimensional arrays of equal size")
        if len(masses) == 0 or np.any(masses <= 0) or np.any(lengths <= 0):
            raise ValueError("masses and lengths must be positive and non-empty")
        if self.gravity <= 0:
            raise ValueError("gravity must be positive")
        object.__setattr__(self, "masses", masses)
        object.__setattr__(self, "lengths", lengths)

    @property
    def n(self) -> int:
        return len(self.masses)

    @property
    def cumulative_masses(self) -> np.ndarray:
        # M_i = sum_{k=i}^n m_k
        return np.cumsum(self.masses[::-1])[::-1]


class NpendulumModel:
    """Right-hand side and diagnostics for an arbitrary coupled pendulum."""

    def __init__(self, parameters: PendulumParameters):
        self.parameters = parameters

    def terms(self, theta: np.ndarray, omega: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        p = self.parameters
        theta = np.asarray(theta, dtype=float)
        omega = np.asarray(omega, dtype=float)
        if theta.shape != (p.n,) or omega.shape != (p.n,):
            raise ValueError(f"state vectors must have shape ({p.n},)")

        difference = theta[:, None] - theta[None, :]
        # max(i,j) in one-based notation is max(i,j) in zero-based indices too.
        tail_mass = p.cumulative_masses[np.maximum.outer(np.arange(p.n), np.arange(p.n))]
        A = tail_mass * p.lengths[:, None] * p.lengths[None, :] * np.cos(difference)
        V = np.sum(
            tail_mass
            * p.lengths[:, None]
            * p.lengths[None, :]
            * omega[None, :] ** 2
            * np.sin(difference),
            axis=1,
        )
        G = p.cumulative_masses * p.gravity * p.lengths * np.sin(theta)
        return A, V, G

    def accelerations(self, theta: np.ndarray, omega: np.ndarray) -> np.ndarray:
        A, V, G = self.terms(theta, omega)
        # Solve A theta_ddot = -(V + G), avoiding an explicit inverse.
        return np.linalg.solve(A, -(V + G))

    def rhs(self, _time: float, state: np.ndarray) -> np.ndarray:
        n = self.parameters.n
        theta, omega = np.asarray(state[:n]), np.asarray(state[n:])
        return np.concatenate((omega, self.accelerations(theta, omega)))

    def energy(self, state: np.ndarray) -> float:
        n = self.parameters.n
        theta, omega = np.asarray(state[:n]), np.asarray(state[n:])
        A, _, _ = self.terms(theta, omega)
        kinetic = 0.5 * omega @ A @ omega
        potential = -np.sum(self.parameters.cumulative_masses * self.parameters.gravity * self.parameters.lengths * np.cos(theta))
        return float(kinetic + potential)

    def positions(self, theta: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        p = self.parameters
        x = np.cumsum(p.lengths * np.sin(theta))
        y = -np.cumsum(p.lengths * np.cos(theta))
        return np.concatenate(([0.0], x)), np.concatenate(([0.0], y))
