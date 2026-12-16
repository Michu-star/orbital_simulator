import numpy as np

from physics import AU, EARTH_MASS, YEAR, Body, Simulation
from gui import draw_window

# The units used are:
# a.u. for distance
# Earth years for time
# Earth masses for mass

def main():
    sun = Body(
        np.array([
            [0, 0, 0],
            [0, -0.003369, 0]
        ]),
        332950,
        696000,
        color=(1, 0.878, 0)
    )

    mercury = Body(
        np.array([
            [0.387, 0, 0],
            [0, 10.1, 0]
        ]),
        0.055,
        2440,
        color=(0.678, 0.678, 0.678)
    )

    venus = Body(
        np.array([
            [0.724, 0, 0],
            [0, 7.38, 0]
        ]),
        0.815,
        6052,
        color=(0.949, 0.902, 0.62)
    )

    earth = Body(
        np.array([
            [1, 0, 0],
            [0, 2*np.pi, 0]
        ]),
        1,
        6371,
        color=(0.024, 0.89, 0.831)
    )

    moon = Body(
        np.array([
            [1 + 2.57e-3, 0, 0],
            [0, 2*np.pi + 0.216, 0]
        ]),
        0.012,
        1737,
        color=(0.769, 0.769, 0.769)
    )

    mars = Body(
        np.array([
            [1.524, 0, 0],
            [0, 5.09, 0]
        ]),
        0.107,
        3390,
        color=(0.922, 0.38, 0)
    )

    jupiter = Body(
        np.array([
            [5.204, 0, 0],
            [0, 2.754, 0]
        ]),
        317.8,
        69911,
        color=(0.851, 0.647, 0.416)
    )

    saturn = Body(
        np.array([
            [9.583, 0, 0],
            [0, 2.030, 0]
        ]),
        95.16,
        58232,
        color=(0.949, 0.835, 0.553)
    )

    uranus = Body(
        np.array([
            [19.218, 0, 0],
            [0, 1.433, 0]
        ]),
        14.54,
        25362,
        color=(0.604, 0.922, 0.894)
    )

    neptune = Body(
        np.array([
            [30.11, 0, 0],
            [0, 1.145, 0]
        ]),
        17.15,
        24622,
        color=(0.208, 0.404, 0.831)
    )

    sun2 = Body(
        np.array([
            [4, 0, 0],
            [-4, -0.003369, 0]
        ]),
        3329500,
        6960000,
        color=(1, 0.878, 0)
    )

    body1 = Body(
        np.array([
            [0, 0, 0],
            [0, 0, 0]
        ]),
        332950,
        696000,
        color=(1, 0.878, 0)
    )

    body2 = Body(
        np.array([
            [2, 0, 0],
            [0, 0, 0]
        ]),
        332950,
        696000,
        color=(1, 0.878, 0)
    )

    body3 = Body(
        np.array([
            [-2, 0, 0],
            [0, 0, 0]
        ]),
        332950,
        696000,
        color=(1, 0.878, 0)
    )

    body4 = Body(
        np.array([
            [0, 2, 0],
            [0, 0, 0]
        ]),
        332950,
        696000,
        color=(1, 0.878, 0)
    )

    body5 = Body(
        np.array([
            [0, -2, 0],
            [0, 0, 0]
        ]),
        332950,
        696000,
        color=(1, 0.878, 0)
    )

    #bodies_list = [sun, mercury, venus, moon, earth, mars, jupiter, saturn, uranus, neptune, sun2]
    bodies_list = [body1, body2, body3, body4, body5]

    G = 6.674e-11 * EARTH_MASS * AU**-3 * YEAR**2

    t = np.linspace(0, 5, 2000)

    simulation = Simulation(bodies_list, G)

    sol_t, sol_y, sol_m = simulation.evolve(t)

    energy = simulation.get_energy(sol_y, sol_m)
    relative_energy_error = (energy - energy[0]) / energy[0]

    momentum = simulation.get_momentum(sol_y, sol_m)

    angular_momentum = simulation.get_angular_momentum(sol_y, sol_m)
    if angular_momentum[0, 2] != 0:
        relative_ang_momentum_err = (angular_momentum[:, 2] - angular_momentum[0, 2]) / angular_momentum[0, 2]
    else:
        relative_ang_momentum_err = angular_momentum[:, 2] - angular_momentum[0, 2]


    draw_window(simulation, sol_y, sol_t, relative_energy_error, momentum, 0, relative_ang_momentum_err)


if __name__ == "__main__":
    main()