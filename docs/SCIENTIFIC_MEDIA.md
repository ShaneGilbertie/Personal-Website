# Scientific decorative media

These original silent films are prerendered, not live simulations. Their camera, display time, bloom, brightness, bunch envelope and visible trail retention are artistic. The particle paths and induction circuit response follow the idealized equations below. The site intentionally labels the collision events synthetic and the induction model idealized.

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
