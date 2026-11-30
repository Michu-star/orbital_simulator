import numpy as np
from physicslib.ode import *

class Body:
    def __init__(self, mass, initial_state, color=(0.5, 0.5, 0.5)):
        self.mass = mass
        self.initial_state = initial_state.flatten()
        self.color = color

class Simulation:
    def __init__(self, bodies, G):
        self.bodies = bodies
        self.m = np.array([body.mass for body in bodies])
        self.N = len(bodies)
        self.identity_matrix = np.eye(self.N)
        self.G = G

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

        sol = rk4(t, initial_system_state, self.state_derivative, args=())

        sol = sol.reshape((len(t), len(self.bodies), 6))

        return sol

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