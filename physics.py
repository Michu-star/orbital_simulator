import numpy as np
from physicslib.ode import *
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
    def __init__(self, bodies, G):
        self.bodies = bodies
        self.m = np.array([body.mass for body in bodies])
        self.N = len(bodies)
        self.identity_matrix = np.eye(self.N)
        self.G = G
        self.radii = np.array([body.r for body in bodies])
        self.radii_sum = self.radii[None, :] + self.radii[:, None]

    def state_derivative(self, t, state):
        state = state.reshape((self.N, 6))

        r = state[:, :-3]
        v = state[:, 3:]

        dr = r[None, :, :] - r[:, None, :]
        d_safe = np.linalg.norm(dr, axis=2) + self.identity_matrix # adding the identity matrix prevents division by 0

        a = np.sum(self.G * self.m[None, :, None] * dr / d_safe[:, :, None] ** 3, axis=1)

        return np.concatenate((v, a), axis=1).flatten()

    def evolve(self, t):
        initial_system_state = np.concatenate([body.initial_state for body in self.bodies])

        #sol = rk4(t, initial_system_state, self.state_derivative, args=())
        #sol = sol.reshape((len(t), len(self.bodies), 6))

        def collision(t, state, tol=3):
            state = state.reshape((self.N, 6))
            r = state[:, :-3]

            dr = r[None, :, :] - r[:, None, :]
            d_safe = np.linalg.norm(dr, axis=2)
            np.fill_diagonal(d_safe, np.inf)

            return np.min(d_safe - tol * self.radii_sum)

        collision.terminal = True
        collision.direction = -1

        events = [collision]

        sol = solve_ivp(self.state_derivative,
                        (t[0], t[-1]),
                        initial_system_state,
                        method='RK45',
                        t_eval=t,
                        rtol=1e-9,
                        atol=1e-12,
                        events=events)

        if len(sol.t_events[0]) > 0:
            sol_t = np.concatenate([sol.t, sol.t_events[0]])
            sol_y = np.concatenate([sol.y.T, sol.y_events[0]]).reshape((len(sol_t), len(self.bodies), 6))

            return sol_t, sol_y, sol.t_events, sol.y_events
        else:
            return sol.t, sol.y.T.reshape((len(sol.t), len(self.bodies), 6)), sol.t_events, sol.y_events

    def get_energy(self, solution):
        result = np.zeros(len(solution))
        r = solution[:, :, :3]

        for i, body in enumerate(self.bodies):
            v = solution[:, i, 3:]

            kin = 0.5 * body.mass * np.linalg.norm(v, axis=1) ** 2
            pot = np.zeros(len(solution))
            for j, body_due in enumerate(self.bodies):
                if i >= j:
                    continue
                else:
                    dr = r[:, i] - r[:, j]

                    pot += (
                            -self.G * body.mass * body_due.mass
                            / np.linalg.norm(dr, axis=1)
                    )

            result += kin + pot

        return result

    def get_momentum(self, solution):
        result = np.zeros((len(solution), 3))

        for i, body in enumerate(self.bodies):
            v = solution[:, i, 3:]

            result += body.mass * v

        return result

    def get_angular_momentum(self, solution):
        r = solution[:, :, :3]
        v = solution[:, :, 3:]

        r_cm = np.zeros((len(solution), 3))
        v_cm = np.zeros((len(solution), 3))

        m_total = sum(body.mass for body in self.bodies)

        for i, body in enumerate(self.bodies):
            r_cm += body.mass * r[:, i]
            v_cm += body.mass * v[:, i]

        r_cm = r_cm / m_total
        v_cm = v_cm / m_total

        result = np.zeros((len(solution), 3))

        for i, body in enumerate(self.bodies):
            r_rel = r[:, i] - r_cm
            v_rel = v[:, i] - v_cm

            result += body.mass * np.cross(r_rel, v_rel)

        return result