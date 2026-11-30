# 3D $N$-Body Orbital Simulator

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?style=flat&logo=qt&logoColor=white)](https://riverbankcomputing.com/software/pyqt/)
[![NumPy](https://img.shields.io/badge/Numerics-NumPy-013243?style=flat&logo=numpy&logoColor=white)](https://numpy.org/)
[![Matplotlib](https://img.shields.io/badge/Plotting-Matplotlib-11557c?style=flat)](https://matplotlib.org/)

![Preview](preview.png)

An interactive gravitational $N$-body simulator for the Solar System (Sun, 8 planets, and the Moon) built with Python, `NumPy`, `Matplotlib`, and `PyQt6`, using custom 4th-order Runge–Kutta (`rk4`) integration from [`physicslib`](https://github.com/Michu-star/physicslib).

---

## Physics & Numerical Model

The simulator integrates the coupled Newtonian equations of motion for $N = 10$ point masses in 3D Cartesian coordinates:

$$
\ddot{\mathbf{r}}_i = -G \sum_{j \neq i} m_j \frac{\mathbf{r}_i - \mathbf{r}_j}{\|\mathbf{r}_i - \mathbf{r}_j\|^3}
$$

- **Vectorized Pairwise Gravity**: Computes mutual gravitational accelerations using vectorized NumPy array broadcasting with regularized self-interaction ($\mathbf{0}$ force on the diagonal via identity matrix masking).
- **System of Units**: Astronomical Units ($\text{AU}$) for distance, Earth years ($\text{yr}$) for time, and Earth masses ($M_\oplus$) for mass.
- **Time Integration**: Coupled 60-dimensional first-order state vector integrated over $t \in [0, 50]\text{ yr}$ ($20,000$ steps, $\Delta t = 2.5 \times 10^{-3}\text{ yr} \approx 21.9\text{ h}$) via explicit 4th-order Runge–Kutta (`rk4`).

---

## Conservation Diagnostics

To verify numerical accuracy and monitor integrator drift across the 50-year run, the simulator tracks conserved mechanical quantities at every step:

1. **Relative Total Energy Error**:

$$
\frac{E(t) - E(0)}{E(0)}, \qquad E = \sum_{i} \frac{1}{2} m_i \|\mathbf{v}_i\|^2 - \sum_{i < j} \frac{G m_i m_j}{\|\mathbf{r}_i - \mathbf{r}_j\|}
$$

2. **Total Linear Momentum Drift**:

$$
\mathbf{P}(t) = \sum_{i} m_i \mathbf{v}_i(t)
$$

3. **Relative Center-of-Mass Angular Momentum Error**:

$$
\frac{L_z(t) - L_z(0)}{L_z(0)}, \qquad \mathbf{L}_{\text{CM}} = \sum_{i} m_i (\mathbf{r}_i - \mathbf{r}_{\text{CM}}) \times (\mathbf{v}_i - \mathbf{v}_{\text{CM}})
$$

---

## Key Features & Interactive GUI (`PyQt6` + `Matplotlib`)

- **High-Performance In-Place Rendering**: Mutates existing Matplotlib artists (`set_data` / `set_xdata`) rather than redrawing the scene from scratch, providing smooth 30+ FPS animation across 20,000 integration frames.
- **Play / Pause Playback**: Real-time automated playback driven by an asynchronous `QTimer` with signal decoupling to ensure responsive UI controls.
- **Dynamic Speed Control (`QSpinBox`)**: Adjust animation rate in real time from **1 to 100 frames/tick**. Allows detailed frame-by-frame observation of fast inner planets or accelerated multi-decade sweeps of outer solar system orbits, cleanly snapping to the final frame.
- **Interactive Time Scrubber (`QSlider`)**: Scrub bi-directionally through the 50-year trajectory history with synchronized vertical markers across all diagnostic subplots.
- **Trajectory Visibility Toggle**: Toggle orbital trail lines on and off on the fly to declutter the viewport during multi-revolution playback.
- **Preserved Zoom & Pan**: Freely zoom into individual planets with Matplotlib's navigation tools without the camera resetting on playback or scrub events.
- **Themed Dark Space Visuals**: Modern `#1e1e2e` space background with custom planetary color palettes and translucent alpha-blended orbital paths.
- **Reference Frame Toggle**: Switch between the heliocentric **Solar System view** ($\pm 31\text{ AU}$) and a co-moving **Earth–Moon view** ($\pm 0.004\text{ AU}$).

---

## Project Structure

- `physics.py` — `Body` data class, `Simulation` model with vectorized pairwise gravity, and total energy, momentum, and center-of-mass angular momentum diagnostics.
- `main.py` — Solar system initial conditions, unit conversions, integration run, and application bootstrap.
- `gui.py` — `PyQt6` `MainWindow` with multi-panel layout, navigation toolbar, scrubber slider, play/pause controls, speed spinbox, trajectory toggle, and reference frame toggle.
- `plotting.py` — Artist initialization and update routines for the 2D orbital scene and conservation subplots.

---

## Installation & Usage

```bash
pip install -r requirements.txt
python main.py
```
