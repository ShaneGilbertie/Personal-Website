# Computational project assets

The owner supplied a curated handoff (manifest SHA-256 verification passed) and confirmed SCUDEM team permission and collective attribution. Only selected website-facing assets are included; private vault notes, reference whiteboard, ionospheric data/code/plots and electromagnetic wave material are excluded. The existing CV research description is retained.

## SCUDEM
Five updated standalone MATLAB scripts use the original illustrative model and parameters, with larger fonts, distinct line styles, annotated thresholds and a consistent purple/copper palette. Run each script in MATLAB to export its matching PNG next to the script. MATLAB was not available in the implementation environment: the website PNGs were rendered by tools/render_scudem_figures.py (NumPy/Matplotlib) with the equivalent equations, parameters, domains and styling. The MATLAB scripts were not executed here. These are revised, final-model-aligned figures and scripts, not verified exact submission versions or empirical data. The original team video is linked; credit is to the SCUDEM team.

## N-body
Original Python source and benchmark figures are copied from the curated archive. The original Python code is downloadable individually and as a ZIP. The browser uses the supplied softened gravity and kick-drift-kick Velocity Verlet model with a planar projection of 3D state. Presets are illustrative and separate from the original benchmark outputs.

## N-pendulum
The original Python implementation uses adaptive SciPy DOP853; the browser uses a fixed-step RK4 scheme solving the same Lagrangian mass matrix at each stage. The browser supports 1–8 links and includes relative-energy diagnostics. Original source, README, requirements and tests are downloadable in a ZIP.

## Verification
npm test covers the core numerical checks from the archive in addition to the existing physics tests. Browser ports have not been comprehensively benchmarked against the complete desktop experiments.
