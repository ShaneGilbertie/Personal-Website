# Scientific decorative media

The website now uses interactive browser-based 3D simulations by default, with the original silent prerendered films retained as a fallback. Their camera, display time, bloom, brightness, bunch envelope and visible trail retention are artistic. The particle paths and induction circuit response follow the idealized equations below. The site intentionally labels the collision events synthetic and the induction model idealized.

## Particle collision

Three reproducible, independently seeded center-of-momentum events with differing multiplicities and energies. The reaction is a toy kinematically allowed proton-proton final state containing two protons and equal counts of positive and negative pions. It is not an LHC event sample, QCD shower/hadronization simulation, or realistic probability distribution. Initial momenta are randomized in two broad jet-like streams plus wide-angle directions, projected to zero total momentum, then scaled by a numerical root solve so the sum of relativistic particle energies equals the specified center-of-momentum energy (48, 65, or 56 GeV). The script asserts charge, momentum and energy conservation to numerical tolerance. Positive and negative charge tracks are rendered in different combinations of the site's colors; they are not detector readouts. The incoming protons travel oppositely along x.

For a constant 3.8 T magnetic field along the x-axis, in units of GeV for momentum/energy and meters for ct, the transverse momentum rotates at angular rate -0.299792458 q B / E per meter of ct, from the relativistic Lorentz force. The script evaluates its analytic helix and translates along the field using p_x/E. It checks initial velocity and speed conservation. A finite retention volume and perspective camera are illustrative.

## Electromagnetic induction

A point magnetic dipole oriented along the x-axis approximates a bar magnet moving coaxially with 24 ideal thin loops of radius 0.86 m. The ideal point-dipole field-line surfaces obey r = C sin²(theta). The linked flux through a circular turn with axial separation d is obtained by integrating the magnetic vector potential around its circumference:

    Phi(d) = mu0 m R² / [2(R² + d²)^(3/2)].

The total linked flux sums this expression over all turns. Faraday's law gives EMF = -d(Phi_total)/dt using the analytic derivative and the prescribed magnet speed; the code compares with a centered finite difference. The series RL equation L dI/dt + R I = EMF is integrated with an exponential midpoint update to periodic steady state. Signed current controls the direction and intensity of illustrative markers; it is not directly measured current. The induction animation does not solve the coupled magnet/circuit dynamics or display the coil's self-field. The shown bar magnet has finite visual size, while the field uses a point-dipole approximation. Optical effects are not physical radiation.

## Reproduce

Install Python with NumPy and Pillow, plus ffmpeg with libx264, then from the repository root:

```bash
python -m pip install numpy pillow
python tools/render_scientific_media.py
npm run build
```

The source writes the MP4s and WebP poster images into public/animations.

## Interactive controls

The browser implementation is in `src/simulations/`. `physics.js` contains independently testable model functions; `collider.js` and `induction.js` render them using Three.js. The collider control specifies the number of opposing proton pairs (1–3), each treated as an independent two-proton interaction at a slightly offset vertex; it is not a simultaneous many-body scattering calculation. The outgoing pion multiplicity and uniform magnetic field are adjustable. Each per-pair event has 56 GeV total COM energy, and events are regenerated with new seeds. The synthetic distribution is not a QCD event generator. The solenoid control changes the number of ideal thin turns, the prescribed magnet's speed, and its dipole moment. The model calculates linked flux, EMF and RL current; a continuous 3D copper helix stands in for the discrete thin loops. The coil's own field and magnet back-reaction are omitted. The opaque wire uses depth-tested geometry and field lines can be hidden. Both viewers support rotation about the horizontal beam/coil axis, drag orbit, keyboard orbit, zoom, and pause. The bottom gallery uses mutually exclusive selection buttons while preserving each simulation’s controls and state. Directional arrowheads along the coil tangent move with the sign of the calculated conventional current; cream indicates positive (counterclockwise viewed from +x), lavender indicates negative (clockwise viewed from +x), and the direction display shows approximately zero below 0.05 µA. Arrow travel speed is visually scaled.

Run `npm test` to check conservation, the field-free track limit, the initial Lorentz velocity and Faraday/RL calculations.

## Decorative collision banner

The homepage collision banner uses the same synthetic kinematics and relativistic trajectories as the previous collider simulation, but with randomized events and explicitly artistic 2D projection into a shallow full-width strip. It is not a detector measurement. It runs only when visible, respects reduced motion through a static poster, and offers a discreet pause control for accessibility. The prior interactive collider implementation remains in the source tree for potential reuse, but is no longer shown in the gallery.
