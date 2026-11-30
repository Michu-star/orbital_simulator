import numpy as np
import matplotlib.pyplot as plt

def draw_scene(ax, solution, frame, colors, view_mode, draw_trajectories):
    trajectories = []
    dots = []
    for i in range(solution.shape[1]):
        # Plot the trajectory
        if draw_trajectories:
            traj, = ax.plot(solution[:frame + 1, i, 0], solution[:frame + 1, i, 1], color=colors[i] + (0.5,))
            trajectories.append(traj)

        # Plot the position at a particular frame
        dot, = ax.plot(solution[frame, i, 0], solution[frame, i, 1], marker='o', color=colors[i])
        dots.append(dot)

    ax.set_aspect('equal')
    ax.set_xlabel("x / a.u.")
    ax.set_ylabel("y / a.u.")

    return trajectories, dots

def draw_energy_plot(ax, t, relative_energy_error, frame):
    ax.plot(t, relative_energy_error)
    vline = ax.axvline(t[frame], linestyle='dashed', label=f'{relative_energy_error[frame]}')

    ax.set_ylabel("Rel. energy err.")

    return vline

def draw_momentum_plot(ax, t, momentum, momentum_axis, frame):
    ax.plot(t, momentum[:, momentum_axis])
    vline = ax.axvline(t[frame], linestyle='dashed', label=f'{momentum[frame, momentum_axis]}')

    if momentum_axis == 0:
        momentum_axis = 'x'
    elif momentum_axis == 1:
        momentum_axis = 'y'
    else:
        momentum_axis = 'z'

    ax.set_ylabel(f'{momentum_axis} momentum vs time')

    return vline

def draw_ang_momentum_plot(ax, t, rel_ang_momentum_err, frame):
    ax.plot(t, rel_ang_momentum_err)
    vline = ax.axvline(t[frame], linestyle='dashed', label=f'{rel_ang_momentum_err[frame]}')

    ax.set_xlabel("t / years")
    ax.set_ylabel("Rel. ang. momentum err.")

    return vline
