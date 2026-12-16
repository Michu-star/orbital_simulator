import numpy as np
from scipy.integrate import solve_ivp

# All 3 in SI units
AU = 1.496e11
EARTH_MASS = 5.97e24
YEAR = 3600*24*365.25

class Body:
    # Mass in Earth masses, initial state in a.u./Earth year, but radius in km and density in g/cm^3
    def __init__(self, initial_state, mass, radius=None, density=5, color=(0.5, 0.5, 0.5)):
        self.mass = mass
        self.initial_state = initial_state.flatten()
        self.color = color
        if radius is None:
            unit_corr_factor = (1000 * EARTH_MASS) ** (1/3) / 100 / AU
            self.r = (3 * mass / (4 * np.pi * density)) ** (1/3) * unit_corr_factor
        else:
            self.r = radius / AU * 1000

class Simulation:
    def __init__(self, bodies, G, tol=3):
        self.bodies = bodies
        self.m = np.array([body.mass for body in bodies])
        self.N = len(bodies)
        self.G = G
        self.radii = np.array([body.r for body in bodies])
        self.tol = tol

    def find_gaps(self, state, radii_sum):
        state = state.reshape((-1, 6))
        r = state[:, :-3]

        dr = r[None, :, :] - r[:, None, :]
        d_safe = np.linalg.norm(dr, axis=2)
        np.fill_diagonal(d_safe, np.inf)

        return d_safe - self.tol * radii_sum

    def find_colliding_pair(self, gaps, active):
        i_act, j_act = np.unravel_index(np.argmin(gaps), gaps.shape)
        active_idx = np.flatnonzero(active)
        return active_idx[i_act], active_idx[j_act]

    def unpack_segment(self, sol, active):
        collided = len(sol.t_events[0]) > 0
        if collided:
            if len(sol.t) > 0:
                seg_t = np.concatenate([sol.t, sol.t_events[0]])
                seg_y_act = np.concatenate([sol.y.T, sol.y_events[0]])
            else:
                seg_t = sol.t_events[0]
                seg_y_act = sol.y_events[0]
        else:
            seg_t = sol.t
            seg_y_act = sol.y.T

        seg_y = np.full((len(seg_t), self.N, 6), np.nan)
        seg_y[:, active, :] = seg_y_act.reshape((len(seg_t), active.sum(), 6))

        return seg_t, seg_y, collided

    def resolve_collisions(self, current_state, masses, radii, active, rsum_act):
        gaps = self.find_gaps(current_state[active], rsum_act)
        while active.sum() > 1 and np.min(gaps) < 1e-12:
            i, j = self.find_colliding_pair(gaps, active)

            if masses[i] < masses[j]:
                i, j = j, i

            current_state[i] = (masses[i] * current_state[i] + masses[j] * current_state[j]) / (masses[i] + masses[j])
            masses[i] = masses[i] + masses[j]
            radii[i] = (radii[i] ** 3 + radii[j] ** 3) ** (1 / 3)
            active[j] = False
            r_act = radii[active]
            rsum_act = r_act[None, :] + r_act[:, None]

            gaps = self.find_gaps(current_state[active], rsum_act)

    def state_derivative(self, t, state, m_active, eye_active):
        state = state.reshape((-1, 6))

        r = state[:, :-3]
        v = state[:, 3:]

        dr = r[None, :, :] - r[:, None, :]
        d_safe = np.linalg.norm(dr, axis=2) + eye_active # adding the identity matrix prevents division by 0

        a = np.sum(self.G * m_active[None, :, None] * dr / d_safe[:, :, None] ** 3, axis=1)

        return np.concatenate((v, a), axis=1).flatten()

    def evolve(self, t):
        masses = self.m.copy()
        radii = self.radii.copy()
        active = np.ones(len(self.bodies), dtype=bool)
        current_state = np.array([body.initial_state for body in self.bodies], dtype=float)

        # Merge initially overlapping bodies
        r_act = radii[active]
        rsum_act = r_act[None, :] + r_act[:, None]
        self.resolve_collisions(current_state, masses, radii, active, rsum_act)

        t_curr = t[0]
        t_remaining = t
        t_chunks = []
        y_chunks = []
        m_chunks = []

        while t_curr < t[-1]:
            m_act = masses[active]
            eye_act = np.eye(len(m_act))
            r_act = radii[active]
            rsum_act = r_act[None, :] + r_act[:, None]

            def collision(t, state):
                return np.min(self.find_gaps(state, rsum_act))

            collision.terminal = True
            collision.direction = -1

            sol = solve_ivp(lambda t, y: self.state_derivative(t, y, m_act, eye_act),
                            (t_curr, t[-1]),
                            current_state[active].flatten(),
                            method='RK45',
                            t_eval=t_remaining,
                            rtol=1e-9,
                            atol=1e-12,
                            events=collision)

            if not sol.success: raise RuntimeError(sol.message)

            seg_t, seg_y, collided = self.unpack_segment(sol, active)

            t_chunks.append(seg_t)
            y_chunks.append(seg_y)

            seg_m = np.zeros((len(seg_t), self.N))
            seg_m[:, active] = m_act
            m_chunks.append(seg_m)

            if not collided:
                break

            current_state = seg_y[-1].copy()

            self.resolve_collisions(current_state, masses, radii, active, rsum_act)

            t_curr = seg_t[-1]
            t_remaining = t[t > t_curr]

        sol_t = np.concatenate(t_chunks)
        sol_y = np.concatenate(y_chunks)
        sol_m = np.concatenate(m_chunks)

        return sol_t, sol_y, sol_m

    def get_energy(self, sol_y, sol_m):
        r = sol_y[:, :, :3]
        v = sol_y[:, :, 3:]

        dr = r[:, None, :, :] - r[:, :, None, :]
        self_potential_killer = np.zeros((self.N, self.N))
        np.fill_diagonal(self_potential_killer, np.inf)
        d_safe = np.linalg.norm(dr, axis=3) + self_potential_killer[None, :, :]

        pot = - 0.5 * np.nansum(self.G * sol_m[:, :, None] * sol_m[:, None, :] / d_safe, axis=(1, 2))

        kin = np.nansum(0.5 * sol_m * np.linalg.norm(v, axis=2) ** 2, axis=1)

        return pot + kin

    def get_momentum(self, sol_y, sol_m):
        return np.nansum(sol_m[:, :, None] * sol_y[:, :, 3:], axis=1)

    def get_angular_momentum(self, sol_y, sol_m, ref_point=None):
        r = sol_y[:, :, :3]
        v = sol_y[:, :, 3:]

        if ref_point is None:
            m_total = np.sum(sol_m[0])
            state_cm = np.nansum(sol_m[:, :, None] * sol_y, axis=1) / m_total

            r_ref = state_cm[:, :3]
            v_ref = state_cm[:, 3:]
        elif ref_point.ndim == 1:
            r_ref = ref_point[None, :3]
            v_ref = ref_point[None, 3:]
        elif ref_point.ndim == 2:
            r_ref = ref_point[:, :3]
            v_ref = ref_point[:, 3:]
        else:
            raise NotImplementedError

        r_rel, v_rel = r - r_ref[:, None, :], v - v_ref[:, None, :]

        return np.nansum(sol_m[:, :, None] * np.cross(r_rel, v_rel), axis=1)