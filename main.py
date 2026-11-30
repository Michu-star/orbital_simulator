import numpy as np

from physics import *
from gui import draw_window

# The units used are:
# a.u. for distance
# earth years for time
# earth masses for mass

def main():
    sun = Body(
        332950,
        np.array([
            [0, 0, 0],
            [0, -0.003369, 0]
        ]),
        (1, 0.878, 0)
    )

    mercury = Body(
        0.055,
        np.array([
            [0.387, 0, 0],
            [0, 10.1, 0]
        ]),
        (0.678, 0.678, 0.678)
    )

    venus = Body(
        0.815,
        np.array([
            [0.724, 0, 0],
            [0, 7.38, 0]
        ]),
        (0.949, 0.902, 0.62)
    )

    earth = Body(
        1,
        np.array([
            [1, 0, 0],
            [0, 2*np.pi, 0]
        ]),
        (0.024, 0.89, 0.831)
    )

    moon = Body(
        0.012,
        np.array([
            [1 + 2.57e-3, 0, 0],
            [0, 2*np.pi + 0.216, 0]
        ]),
        (0.769, 0.769, 0.769)
    )

    mars = Body(
        0.107,
        np.array([
            [1.524, 0, 0],
            [0, 5.09, 0]
        ]),
        (0.922, 0.38, 0)
    )

    jupiter = Body(
        317.8,
        np.array([
            [5.204, 0, 0],
            [0, 2.754, 0]
        ]),
        (0.851, 0.647, 0.416)
    )

    saturn = Body(
        95.16,
        np.array([
            [9.583, 0, 0],
            [0, 2.030, 0]
        ]),
        (0.949, 0.835, 0.553)
    )

    uranus = Body(
        14.54,
        np.array([
            [19.218, 0, 0],
            [0, 1.433, 0]
        ]),
        (0.604, 0.922, 0.894)
    )

    neptune = Body(
        17.15,
        np.array([
            [30.11, 0, 0],
            [0, 1.145, 0]
        ]),
        (0.208, 0.404, 0.831)
    )

    bodies_list = [sun, mercury, venus, moon, earth, mars, jupiter, saturn, uranus, neptune]

    G = 6.674 * 10 ** -11 * 5.97e24 * 1.496e11**-3 * (3600*24*365.25)**2

    t = np.linspace(0, 50, 20000)

    simulation = Simulation(bodies_list, G)

    solution = simulation.evolve(t)

    energy = simulation.get_energy(solution)
    relative_energy_error = (energy - energy[0]) / energy[0]

    momentum = simulation.get_momentum(solution)

    angular_momentum = simulation.get_angular_momentum(solution)
    relative_ang_momentum_err = (angular_momentum[:, 2] - angular_momentum[0, 2]) / angular_momentum[0, 2]


    draw_window(simulation, solution, t, relative_energy_error, momentum, 0, relative_ang_momentum_err)


if __name__ == "__main__":
    main()