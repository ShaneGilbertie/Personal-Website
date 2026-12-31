"""Numerical integration wrapper."""

import numpy as np
from scipy.integrate import solve_ivp

from .model import NpendulumModel


def integrate(model: NpendulumModel, initial_state: np.ndarray, duration: float = 20.0, samples: int = 4000):
    """Integrate the 2n first-order system with dense output samples."""
    times = np.linspace(0.0, duration, samples)
    return solve_ivp(
        model.rhs,
        (0.0, duration),
        np.asarray(initial_state, dtype=float),
        t_eval=times,
        rtol=1e-9,
        atol=1e-11,
        method="DOP853",
    )
