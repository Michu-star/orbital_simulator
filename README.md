# 3D $N$-Body Orbital Simulator

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?style=flat&logo=qt&logoColor=white)](https://riverbankcomputing.com/software/pyqt/)
[![NumPy](https://img.shields.io/badge/Numerics-NumPy-013243?style=flat&logo=numpy&logoColor=white)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/ODE%20Solver-SciPy-8CAAE6?style=flat&logo=scipy&logoColor=white)](https://scipy.org/)
[![Matplotlib](https://img.shields.io/badge/Plotting-Matplotlib-11557c?style=flat)](https://matplotlib.org/)

![Preview](preview.png)

An interactive gravitational $N$-body simulator built with Python, `NumPy`, `SciPy`, `Matplotlib`, and `PyQt6`, featuring adaptive Runge–Kutta (`RK45`) integration, event-driven inelastic collisions, and vectorized conservation diagnostics.

---

## Physics & Numerical Model

The simulator integrates the coupled Newtonian equations of motion for $N$ gravitating bodies in 3D Cartesian coordinates:

$$
\ddot{\mathbf{r}}_i = -G \sum_{j \neq i} m_j \frac{\mathbf{r}_i - \mathbf{r}_j}{\|\mathbf{r}_i - \mathbf{r}_j\|^3}
$$

- **Vectorized Pairwise Gravity**: Computes mutual gravitational accelerations for all active bodies using NumPy broadcasting with regularized self-interaction ($\mathbf{0}$ force on the diagonal via identity matrix masking).
- **System of Units**: Astronomical Units ($\text{AU}$) for distance, Earth years ($\text{yr}$) for time, and Earth masses ($M_\oplus$) for mass. Physical body radii can be specified directly in $\text{km}$ or computed automatically from mass and density ($\text{g/cm}^3$).
- **Adaptive Time Integration (`RK45`)**: Uses `scipy.integrate.solve_ivp` (`method='RK45'`, `rtol=1e-9`, `atol=1e-12`) to resolve multi-scale dynamics accurately—from rapid close encounters and lunar motion to outer planetary orbits.

---

## Event-Driven Inelastic Collisions

Close encounters are handled continuously via terminal root-finding events inside `solve_ivp` rather than fixed-step overlap checks:

- **Collision Detection**: Integration halts cleanly at the exact instant any active pair reaches the threshold separation:

$$
\|\mathbf{r}_i - \mathbf{r}_j\| = \text{tol} \cdot (R_i + R_j)
$$

  where `tol` is configurable on `Simulation` (default `tol=3`). Initially overlapping bodies are merged before integration starts, and simultaneous or cascading chain mergers are resolved iteratively.
- **Perfectly Inelastic Mergers**: When bodies $i$ and $j$ collide, the lighter body is absorbed into the heavier one, conserving total mass, center-of-mass position, linear momentum, and volume:

$$
m' = m_i + m_j, \qquad \mathbf{y}' = \frac{m_i \mathbf{y}_i + m_j \mathbf{y}_j}{m_i + m_j}, \qquad R' = \left(R_i^3 + R_j^3\right)^{1/3}
$$

- **Dynamic Active-Body Tracking**: Integration resumes seamlessly with the reduced set of active bodies, storing exact collision event timestamps in `sol_t`, per-step masses in `sol_m`, and `NaN`-masked trajectories in `sol_y` for absorbed bodies.

---

## Conservation Diagnostics

All diagnostic routines are fully vectorized across time and bodies using `NaN`-safe NumPy reductions (`np.nansum`) to handle changing active-body counts seamlessly:

1. **Relative Total Energy Error**:

$$
\frac{E(t) - E(0)}{E(0)}, \qquad E = \sum_{i} \frac{1}{2} m_i \|\mathbf{v}_i\|^2 - \sum_{i < j} \frac{G m_i m_j}{\|\mathbf{r}_i - \mathbf{r}_j\|}
$$

2. **Total Linear Momentum**:

$$
\mathbf{P}(t) = \sum_{i} m_i \mathbf{v}_i(t)
$$

3. **Center-of-Mass (or Custom Reference) Angular Momentum Error**:

$$
\frac{L_z(t) - L_z(0)}{L_z(0)}, \qquad \mathbf{L}_{\text{ref}} = \sum_{i} m_i (\mathbf{r}_i - \mathbf{r}_{\text{ref}}) \times (\mathbf{v}_i - \mathbf{v}_{\text{ref}})
$$

   Supports center-of-mass (`ref_point=None`) as well as arbitrary static or moving reference frames, and automatically falls back to absolute error when $L_z(0) = 0$ (e.g. symmetric collapse scenarios).

> **Note on Collisions**: Across inelastic mergers, total mass and linear momentum $\mathbf{P}(t)$ remain strictly conserved, while point-mass mechanical energy and orbital angular momentum exhibit expected physical step changes as kinetic/pairwise-binding energy becomes internal energy and relative orbital angular momentum converts into spin.

---

## Key Features & Interactive GUI (`PyQt6` + `Matplotlib`)

- **High-Performance In-Place Rendering**: Mutates existing Matplotlib artists (`set_data` / `set_xdata`) rather than clearing and redrawing axes, delivering smooth playback across long trajectory histories.
- **Seamless Collision Visualization**: Absorbed bodies cleanly disappear upon impact via `NaN` masking while keeping their pre-collision orbital trails visible.
- **Play / Pause Playback**: Automated playback driven by a `QTimer` with slider signal decoupling for responsive UI controls.
- **Dynamic Speed Control (`QSpinBox`)**: Adjust animation speed in real time from **1 to 100 frames/tick**, snapping cleanly to the final frame at the end of the simulation.
- **Interactive Time Scrubber (`QSlider`)**: Scrub bi-directionally through the full simulation timeline with synchronized vertical time markers on all diagnostic subplots.
- **Trajectory Visibility Toggle**: Show or hide orbital trail lines on the fly (skipping trajectory updates when hidden).
- **Preserved Zoom & Pan**: Freely zoom and pan with Matplotlib's navigation toolbar without the viewport resetting during playback or scrubbing.
- **Themed Dark Space Visuals**: `#1e1e2e` space background with custom per-body colors and translucent alpha-blended orbital trails.
- **Reference Frame Toggle**: Switch between the heliocentric **Solar System view** ($\pm 31\text{ AU}$) and a co-moving **Earth–Moon view** ($\pm 0.004\text{ AU}$).

---

## Project Structure

- `physics.py` — Physical constants (`AU`, `EARTH_MASS`, `YEAR`), `Body` class (with radius/density conversion), and `Simulation` engine featuring vectorized gravity, adaptive `RK45` evolution, event-driven inelastic collision resolution, and vectorized energy/momentum/angular-momentum diagnostics.
- `main.py` — Preset body definitions (Solar System, intruder-star collision, and 5-body symmetric collapse), simulation setup, diagnostic calculation, and GUI bootstrap.
- `gui.py` — `PyQt6` `MainWindow` with multi-panel Matplotlib layout, navigation toolbar, time scrubber, play/pause controls, speed spinbox, trajectory toggle, and view mode toggle.
- `plotting.py` — Artist initialization routines for the orbital scene and conservation subplots.

---

## Installation & Usage

```bash
pip install -r requirements.txt
python main.py
```
