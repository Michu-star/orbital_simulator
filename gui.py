import sys

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QLabel, QPushButton, QSlider, QVBoxLayout, \
                            QHBoxLayout, QCheckBox, QSpinBox

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT

from plotting import *


class MainWindow(QMainWindow):
    def __init__(self, simulation, solution, t, rel_energy_err, momentum, momentum_axis, rel_angular_momentum_err):
        super().__init__()
        self.setWindowTitle("Orbital Simulator")
        self.setGeometry(0, 0, 800, 600)

        self.sim = simulation
        self.sol = solution
        self.colors = [body.color for body in self.sim.bodies]

        self.t = t
        self.rel_energy_err = rel_energy_err
        self.momentum = momentum
        self.momentum_axis = momentum_axis
        self.rel_ang_momentum_err = rel_angular_momentum_err

        self.frame = 0
        self.first_draw = True

        self.view_mode = "solar_system"

        self.draw_trajectories = True

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_simulation)
        self.frames_per_tick = 1
        self.playback = False

        self.create_plots()
        self.create_controls()
        self.create_layout()

        self.update_plot()

    def create_plots(self):
        self.figure = Figure()

        gs = self.figure.add_gridspec(
            3, 2,
            width_ratios=[2, 1]
        )

        self.ax_orbit = self.figure.add_subplot(gs[:, 0])
        self.ax_orbit.set_facecolor('#1e1e2e')
        self.traj_lines, self.planet_dots = draw_scene(self.ax_orbit, self.sol, self.frame,
                                                       self.colors, self.view_mode, self.draw_trajectories)

        self.ax_energy = self.figure.add_subplot(gs[0, 1])
        self.vline_energy = draw_energy_plot(self.ax_energy, self.t, self.rel_energy_err, self.frame)

        self.ax_momentum = self.figure.add_subplot(gs[1, 1])
        self.vline_momentum = draw_momentum_plot(self.ax_momentum, self.t, self.momentum, self.momentum_axis, self.frame)

        self.ax_ang_momentum = self.figure.add_subplot(gs[2, 1])
        self.vline_ang_momentum = draw_ang_momentum_plot(self.ax_ang_momentum,
                                                         self.t, self.rel_ang_momentum_err, self.frame)

        self.canvas = FigureCanvasQTAgg(self.figure)
        self.toolbar = NavigationToolbar2QT(self.canvas, self)

    def create_controls(self):
        self.time_slider = QSlider(Qt.Orientation.Horizontal)

        self.time_slider.setRange(0, len(self.sol) - 1)
        self.time_slider.setSingleStep(1)

        self.time_slider.setValue(0)

        self.time_slider.valueChanged.connect(
            self.on_time_slider_changed
        )

        self.view_button = QPushButton("Earth–Moon view")
        self.view_button.clicked.connect(self.toggle_view)

        self.trajectories_button = QPushButton("Hide trajectories")
        self.trajectories_button.clicked.connect(self.toggle_trajectories)

        self.playback_speed_spinbox = QSpinBox()
        self.playback_speed_spinbox.setRange(1, 100)
        self.playback_speed_spinbox.setSingleStep(1)
        self.playback_speed_spinbox.valueChanged.connect(self.update_playback_speed)

        self.playback_button = QPushButton("Play")
        self.playback_button.clicked.connect(self.toggle_playback)

    def create_layout(self):
        central_widget = QWidget()

        layout = QVBoxLayout()
        controls_layout = QHBoxLayout()

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        controls_layout.addWidget(self.time_slider)
        controls_layout.addWidget(self.playback_button)
        controls_layout.addWidget(QLabel("Animation speed:"))
        controls_layout.addWidget(self.playback_speed_spinbox)
        controls_layout.addWidget(self.trajectories_button)
        controls_layout.addWidget(self.view_button)
        layout.addLayout(controls_layout)

        central_widget.setLayout(layout)

        self.setCentralWidget(central_widget)

    def update_plot(self, keep_zoom=True):
        if self.first_draw:
            self.ax_orbit.set_xlim(-31, 31)
            self.ax_orbit.set_ylim(-31, 31)
        elif keep_zoom and self.view_mode == "solar_system":
            xlim = self.ax_orbit.get_xlim()
            ylim = self.ax_orbit.get_ylim()

        if self.draw_trajectories:
            for i, trajectory in enumerate(self.traj_lines):
                trajectory.set_data(self.sol[:self.frame + 1, i, 0], self.sol[:self.frame + 1, i, 1])

        for i, dot in enumerate(self.planet_dots):
            dot.set_data([self.sol[self.frame, i, 0]], [self.sol[self.frame, i, 1]])

        self.vline_energy.set_xdata([self.t[self.frame], self.t[self.frame]])

        self.vline_momentum.set_xdata([self.t[self.frame], self.t[self.frame]])

        self.vline_ang_momentum.set_xdata([self.t[self.frame], self.t[self.frame]])

        if keep_zoom and not self.first_draw and self.view_mode == "solar_system":
            self.ax_orbit.set_xlim(xlim)
            self.ax_orbit.set_ylim(ylim)

        if self.view_mode == "earth_moon":
            earth_x = self.sol[self.frame, 4, 0]
            earth_y = self.sol[self.frame, 4, 1]
            dist = 0.004
            self.ax_orbit.set_xlim(earth_x - dist, earth_x + dist)
            self.ax_orbit.set_ylim(earth_y - dist, earth_y + dist)

        self.canvas.draw()
        self.first_draw = False

    def on_time_slider_changed(self):
        self.frame = self.time_slider.value()
        self.update_plot()

    def update_simulation(self):
        if self.frame >= len(self.sol) - self.playback_speed_spinbox.value():
            self.frame = len(self.sol) - 1
            self.time_slider.setValue(self.frame)
            self.update_plot()
            self.toggle_playback()
        else:
            self.frame += self.frames_per_tick
            self.time_slider.setValue(self.frame)
            self.update_plot()

    def update_playback_speed(self):
        self.frames_per_tick = self.playback_speed_spinbox.value()

    def toggle_view(self):
        if self.view_mode == "solar_system":
            self.view_mode = "earth_moon"
            self.view_button.setText("Solar system view")
        else:
            self.view_mode = "solar_system"
            self.view_button.setText("Earth Moon view")
            self.ax_orbit.set_xlim(-31, 31)
            self.ax_orbit.set_ylim(-31, 31)

        self.update_plot(keep_zoom=False)

    def toggle_trajectories(self):
        if self.draw_trajectories:
            self.draw_trajectories = False
            self.trajectories_button.setText("Show trajectories")
            for trajectory in self.traj_lines:
                trajectory.set_visible(False)
        else:
            self.draw_trajectories = True
            self.trajectories_button.setText("Hide trajectories")
            for trajectory in self.traj_lines:
                trajectory.set_visible(True)

        self.update_plot()

    def toggle_playback(self):
        if self.playback:
            self.playback = False
            self.playback_button.setText("Play")
            self.timer.stop()
            self.time_slider.blockSignals(False)
        else:
            self.playback = True
            self.playback_button.setText("Pause")
            self.time_slider.blockSignals(True)
            self.timer.start(30)


def draw_window(simulation, solution, t, energy, momentum, momentum_axis , angular_momentum):
    app = QApplication(sys.argv)
    window = MainWindow(simulation, solution, t, energy, momentum, momentum_axis, angular_momentum)
    window.show()
    sys.exit(app.exec())