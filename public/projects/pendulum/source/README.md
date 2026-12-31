# Interactive N-Pendulum Simulator

This project implements the generalized equations

`A(theta) theta_ddot + V(theta, theta_dot) + G(theta) = 0`

directly from the derivation supplied for this project. `pendulum/model.py` keeps the matrix, velocity vector, and gravity vector visibly separate, and uses `numpy.linalg.solve` rather than an explicit inverse.

## Run

```powershell
python -m pip install -r requirements.txt
python main.py
```

The requirements use `pygame-ce`, which provides the normal `import pygame` API and has better support for current Python versions.

The opening Tkinter window asks for the number of pendulums (1–50), simulation time, playback speed, starting angle, and initial angular velocity. After you click **Start simulation**, each link receives an independent randomized length in the range 0.65–1.35 m. The code remains general beyond that range and beyond 50 if you later change the UI limit.

In the pygame window, Space pauses/resumes, `R` resets to the chosen initial conditions, `C` returns to the Tkinter setup window and regenerates the randomized pendulum, and `+`/`-` changes playback speed. The current MVP uses a pre-integrated trajectory for smooth rendering.

## Verify

```powershell
python -m pytest
```

The tests cover the single-pendulum reduction, double-pendulum matrix terms, triple-pendulum integration, and energy conservation. The energy test uses the same un-damped, unforced model as the equations, so small drift primarily reflects adaptive solver tolerances and floating-point arithmetic.
