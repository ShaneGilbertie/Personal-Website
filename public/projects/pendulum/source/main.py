"""Tkinter launcher and interactive pygame view for the generalized model."""

from __future__ import annotations

import numpy as np

from pendulum.integrator import integrate
from pendulum.model import NpendulumModel, PendulumParameters


def _float_setting(variable, label: str, minimum: float, maximum: float, parent):
    """Read and validate a floating-point Tkinter setting."""
    from tkinter import messagebox

    try:
        value = float(variable.get())
    except (TypeError, ValueError):
        messagebox.showerror("Invalid setting", f"{label} must be a number.", parent=parent)
        return None
    if not minimum <= value <= maximum:
        messagebox.showerror(
            "Invalid setting",
            f"{label} must be between {minimum:g} and {maximum:g}.",
            parent=parent,
        )
        return None
    return value


def create_random_parameters(n: int, rng: np.random.Generator | None = None) -> PendulumParameters:
    """Create equal-mass links with independently randomized lengths."""
    if not 1 <= n:
        raise ValueError("n must be at least 1")
    rng = rng or np.random.default_rng()
    lengths = rng.uniform(0.65, 1.35, size=n)
    return PendulumParameters(np.ones(n), lengths, gravity=9.81)


def choose_configuration(previous: dict | None = None) -> dict | None:
    """Show the Tkinter setup window and return settings, or None if cancelled."""
    import tkinter as tk
    from tkinter import messagebox

    previous = previous or {}
    selected: dict | None = None
    root = tk.Tk()
    root.title("N-Pendulum Simulator")
    root.geometry("430x390")
    root.resizable(False, False)

    frame = tk.Frame(root, padx=24, pady=22)
    frame.pack(fill="both", expand=True)
    tk.Label(frame, text="Interactive N-Pendulum Simulator", font=("Segoe UI", 14, "bold")).pack(pady=(0, 12))
    tk.Label(frame, text="How many pendulums should be created?").pack(anchor="w")
    number = tk.IntVar(value=previous.get("n", 3))
    entry = tk.Spinbox(frame, from_=1, to=50, textvariable=number, width=8, justify="center", font=("Segoe UI", 12))
    entry.pack(pady=8)

    duration = tk.StringVar(value=str(previous.get("duration", 60.0)))
    playback_speed = tk.StringVar(value=str(previous.get("speed", 1.0)))
    starting_angle = tk.StringVar(value=str(previous.get("angle_degrees", 20.0)))
    starting_velocity = tk.StringVar(value=str(previous.get("velocity_degrees", 0.0)))

    settings = tk.Frame(frame)
    settings.pack(fill="x", pady=(6, 0))
    fields = (
        ("Simulation time (seconds)", duration),
        ("Playback speed", playback_speed),
        ("Starting angle (degrees)", starting_angle),
        ("Initial angular velocity (deg/s)", starting_velocity),
    )
    for row, (label, variable) in enumerate(fields):
        tk.Label(settings, text=label).grid(row=row, column=0, sticky="w", pady=3)
        tk.Entry(settings, textvariable=variable, width=12).grid(row=row, column=1, sticky="e", pady=3)
    settings.columnconfigure(0, weight=1)
    tk.Label(frame, text="Rod lengths are randomized from 0.65 to 1.35 m on each start.", fg="#555555").pack(pady=(8, 0))

    def start() -> None:
        nonlocal selected
        try:
            value = number.get()
        except (tk.TclError, ValueError):
            messagebox.showerror("Invalid number", "Enter a whole number from 1 to 50.", parent=root)
            return
        if not 1 <= value <= 50:
            messagebox.showerror("Invalid number", "Enter a whole number from 1 to 50.", parent=root)
            return
        duration_value = _float_setting(duration, "Simulation time", 1.0, 3600.0, root)
        speed_value = _float_setting(playback_speed, "Playback speed", 0.05, 10.0, root)
        angle_value = _float_setting(starting_angle, "Starting angle", -180.0, 180.0, root)
        velocity_value = _float_setting(starting_velocity, "Initial angular velocity", -1000.0, 1000.0, root)
        if None in (duration_value, speed_value, angle_value, velocity_value):
            return
        selected = {
            "n": value,
            "duration": duration_value,
            "speed": speed_value,
            "angle_degrees": angle_value,
            "velocity_degrees": velocity_value,
        }
        root.destroy()

    tk.Button(frame, text="Start simulation", command=start, width=18).pack(pady=(14, 0))
    root.bind("<Return>", lambda _event: start())
    root.protocol("WM_DELETE_WINDOW", root.destroy)
    entry.focus_set()
    root.mainloop()
    return selected


def run_simulation(settings: dict) -> bool:
    try:
        import pygame
    except ImportError as exc:
        raise SystemExit("Pygame is required. Install dependencies with: python -m pip install -r requirements.txt") from exc

    n = settings["n"]
    params = create_random_parameters(n)
    model = NpendulumModel(params)
    theta0 = np.full(n, np.deg2rad(settings["angle_degrees"]))
    omega0 = np.full(n, np.deg2rad(settings["velocity_degrees"]))
    state = np.concatenate((theta0, omega0))
    solution = integrate(model, state, duration=settings["duration"], samples=max(1200, int(settings["duration"] * 200)))

    pygame.init()
    screen = pygame.display.set_mode((1000, 760))
    pygame.display.set_caption(f"{n}-Pendulum Simulator — randomized rod lengths")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)
    running, paused, restart_requested, frame = True, False, False, 0
    speed = settings["speed"]
    trail: list[tuple[int, int]] = []
    scale = min(320, 600 / np.sum(params.lengths))

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    frame, trail, paused = 0, [], False
                elif event.key == pygame.K_c:
                    restart_requested = True
                    running = False
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS):
                    speed = min(4.0, speed + 0.25)
                elif event.key == pygame.K_MINUS:
                    speed = max(0.25, speed - 0.25)

        if not paused:
            frame = (frame + max(1, round(8 * speed))) % solution.y.shape[1]
        theta = solution.y[:n, frame]
        xs, ys = model.positions(theta)
        points = [(500 + int(x * scale), 100 - int(y * scale)) for x, y in zip(xs, ys)]
        trail.append(points[-1])
        trail = trail[-1200:]

        screen.fill((15, 20, 30))
        if len(trail) > 1:
            pygame.draw.lines(screen, (80, 130, 180), False, trail, 2)
        pygame.draw.circle(screen, (235, 235, 235), points[0], 8)
        for start, end in zip(points, points[1:]):
            pygame.draw.line(screen, (210, 215, 225), start, end, 4)
            pygame.draw.circle(screen, (235, 105, 85), end, 12)
        label = font.render(f"SPACE pause/resume | R reset | +/- speed {speed:.2f}x | t={solution.t[frame]:.2f}s", True, (230, 230, 230))
        screen.blit(label, (20, 20))
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    return restart_requested


def main() -> None:
    settings = choose_configuration()
    while settings is not None:
        if not run_simulation(settings):
            break
        settings = choose_configuration(settings)


if __name__ == "__main__":
    main()
