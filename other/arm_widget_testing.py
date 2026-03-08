"""
3D Robotic Arm Visualizer — pyqtgraph.opengl + PySide6
------------------------------------------------------
Install deps:
    pip install PySide6 pyqtgraph PyOpenGL PyOpenGL_accelerate numpy

Run:
    python arm_viz.py

To hook up ROS2 later:
    - Replace the sliders with a rclpy subscription
    - Call update_joints() from your topic callback (via Qt signal)
"""

import sys
import os

os.environ["PYQTGRAPH_QT_LIB"] = "PySide6"  # must be before pyqtgraph import

import numpy as np
import pyqtgraph.opengl as gl
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QSlider,
    QLabel,
    QGroupBox,
)
from PySide6.QtCore import Qt


# ── Arm definition ──────────────────────────────────────────────────────────
# Each link: (length_m, axis_of_rotation)
# Axis: 'z' = revolute around Z (pan), 'y' = revolute around Y (tilt)
LINKS = [
    {"length": 0.0, "axis": "z"},  # Joint 0 — base rotation (Z)
    {"length": 0.30, "axis": "y"},  # Joint 1 — shoulder (Y)
    {"length": 0.25, "axis": "y"},  # Joint 2 — elbow (Y)
    {"length": 0.20, "axis": "y"},  # Joint 3 — wrist pitch (Y)
    {"length": 0.10, "axis": "z"},  # Joint 4 — wrist roll (Z)
]
N_JOINTS = len(LINKS)
SCALE = 300  # world-units per metre (just for nice viewport sizing)


# ── Math helpers ─────────────────────────────────────────────────────────────
def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array(
        [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], dtype=float
    )


def rot_y(a):
    c, s = np.cos(a), np.sin(a)
    return np.array(
        [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], dtype=float
    )


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array(
        [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float
    )


def translate(x, y, z):
    T = np.eye(4)
    T[0, 3], T[1, 3], T[2, 3] = x, y, z
    return T


ROT = {"x": rot_x, "y": rot_y, "z": rot_z}


def forward_kinematics(angles_rad):
    """
    Returns list of (origin, end) points for each link in world space.
    angles_rad: list of N_JOINTS floats
    """
    T = np.eye(4)
    segments = []
    for i, link in enumerate(LINKS):
        origin = T[:3, 3].copy()
        T = T @ ROT[link["axis"]](angles_rad[i])
        length = link["length"] * SCALE
        T = T @ translate(0, 0, length)  # links extend along local Z
        end = T[:3, 3].copy()
        segments.append((origin, end))
    return segments


# ── 3D view ──────────────────────────────────────────────────────────────────
class ArmView(gl.GLViewWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(600, 500)
        self.setCameraPosition(distance=350, elevation=25, azimuth=45)
        self.setBackgroundColor("#0d1117")

        # Grid
        grid = gl.GLGridItem()
        grid.setSize(400, 400)
        grid.setSpacing(40, 40)
        grid.setColor((255, 255, 255, 30))
        self.addItem(grid)

        # Axis indicator (small, at origin)
        for vec, color in [
            ([60, 0, 0], (220, 60, 60, 180)),
            ([0, 60, 0], (60, 220, 60, 180)),
            ([0, 0, 60], (60, 120, 220, 180)),
        ]:
            ax = gl.GLLinePlotItem(
                pos=np.array([[0, 0, 0], vec], dtype=float),
                color=color,
                width=2,
                antialias=True,
            )
            self.addItem(ax)

        # Arm link lines (one per link)
        self._link_lines = []
        self._joint_spheres = []  # will hold scatter plots

        colors = [
            (0.3, 0.8, 1.0, 1.0),  # cyan
            (0.4, 0.9, 0.4, 1.0),  # green
            (1.0, 0.8, 0.2, 1.0),  # yellow
            (1.0, 0.5, 0.2, 1.0),  # orange
            (1.0, 0.3, 0.5, 1.0),  # pink
        ]
        for i in range(N_JOINTS):
            line = gl.GLLinePlotItem(
                pos=np.zeros((2, 3)),
                color=colors[i],
                width=6 - i * 0.6,  # taper: base link thicker
                antialias=True,
            )
            self.addItem(line)
            self._link_lines.append(line)

            # Joint sphere (scatter with 1 point = sphere proxy)
            sphere = gl.GLScatterPlotItem(
                pos=np.zeros((1, 3)), color=colors[i], size=10 - i, pxMode=True
            )
            self.addItem(sphere)
            self._joint_spheres.append(sphere)

        # End-effector marker
        self._ee = gl.GLScatterPlotItem(
            pos=np.zeros((1, 3)), color=(1.0, 1.0, 1.0, 1.0), size=12, pxMode=True
        )
        self.addItem(self._ee)

        # Initial draw
        self.update_arm([0.0] * N_JOINTS)

    def update_arm(self, angles_rad):
        segments = forward_kinematics(angles_rad)
        for i, (origin, end) in enumerate(segments):
            pts = np.array([origin, end])
            self._link_lines[i].setData(pos=pts)
            self._joint_spheres[i].setData(pos=origin.reshape(1, 3))
        # end-effector = tip of last segment
        self._ee.setData(pos=segments[-1][1].reshape(1, 3))


# ── Control panel ─────────────────────────────────────────────────────────────
class ControlPanel(QWidget):
    JOINT_NAMES = [
        "Base (Z)",
        "Shoulder (Y)",
        "Elbow (Y)",
        "Wrist Pitch (Y)",
        "Wrist Roll (Z)",
    ]
    RANGES = [(-180, 180), (-90, 90), (-135, 135), (-120, 120), (-180, 180)]

    def __init__(self, on_change):
        super().__init__()
        self.on_change = on_change
        self.sliders = []
        self.value_labels = []

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel("Joint Control")
        title.setStyleSheet(
            "color: #cdd9e5; font-size: 14px; font-weight: bold; padding: 4px 0;"
        )
        layout.addWidget(title)

        for i, name in enumerate(self.JOINT_NAMES):
            box = QGroupBox(name)
            box.setStyleSheet(
                """
                QGroupBox {
                    color: #8b949e;
                    border: 1px solid #21262d;
                    border-radius: 6px;
                    margin-top: 6px;
                    padding: 8px;
                    font-size: 11px;
                }
                QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }
            """
            )
            row = QHBoxLayout(box)

            lo, hi = self.RANGES[i]
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(lo, hi)
            slider.setValue(0)
            slider.setStyleSheet(
                """
                QSlider::groove:horizontal {
                    height: 4px; background: #21262d; border-radius: 2px;
                }
                QSlider::handle:horizontal {
                    width: 14px; height: 14px; margin: -5px 0;
                    background: #58a6ff; border-radius: 7px;
                }
                QSlider::sub-page:horizontal { background: #1f6feb; border-radius: 2px; }
            """
            )
            slider.valueChanged.connect(self._emit)

            val_label = QLabel("  0°")
            val_label.setFixedWidth(40)
            val_label.setStyleSheet(
                "color: #58a6ff; font-size: 12px; font-family: monospace;"
            )

            row.addWidget(slider)
            row.addWidget(val_label)
            layout.addWidget(box)

            self.sliders.append(slider)
            self.value_labels.append(val_label)

        layout.addStretch()

        # Hint for ROS2 hookup
        hint = QLabel("⚡ Swap sliders for rclpy\nsubscription callbacks")
        hint.setStyleSheet("color: #484f58; font-size: 10px; padding: 8px 4px;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

    def _emit(self):
        angles = []
        for i, slider in enumerate(self.sliders):
            deg = slider.value()
            self.value_labels[i].setText(f"{deg:4d}°")
            angles.append(np.deg2rad(deg))
        self.on_change(angles)

    def set_angles_deg(self, angles_deg):
        """Call this from ROS2 callback (via Qt signal) to drive the view."""
        for slider, deg in zip(self.sliders, angles_deg):
            slider.blockSignals(True)
            slider.setValue(int(np.degrees(deg)) if abs(deg) > 0.01 else int(deg))
            slider.blockSignals(False)
        self._emit()


# ── Main window ───────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Robotic Arm Visualizer")
        self.setMinimumSize(900, 560)
        self.setStyleSheet("background-color: #0d1117;")

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.arm_view = ArmView()
        self.controls = ControlPanel(on_change=self.arm_view.update_arm)

        self.controls.setFixedWidth(260)
        self.controls.setStyleSheet("background-color: #161b22;")

        layout.addWidget(self.arm_view, 1)
        layout.addWidget(self.controls)


# ── ROS2 integration stub ────────────────────────────────────────────────────
"""
To wire up ROS2, add this (run BEFORE QApplication):

import rclpy
import threading
from rclpy.node import Node
from sensor_msgs.msg import JointState
from PySide6.QtCore import QObject, Signal

class Bridge(QObject):
    angles_updated = Signal(list)   # emit list of floats (radians)

class ArmNode(Node):
    def __init__(self, bridge: Bridge):
        super().__init__('arm_gui_node')
        self.bridge = bridge
        self.create_subscription(JointState, '/joint_states', self._cb, 10)

    def _cb(self, msg: JointState):
        self.bridge.angles_updated.emit(list(msg.position))

# In main():
rclpy.init()
bridge = Bridge()
node = ArmNode(bridge)

app = QApplication(sys.argv)
win = MainWindow()
bridge.angles_updated.connect(
    lambda angles: win.controls.set_angles_deg(angles)  # or update_arm directly
)
win.show()

ros_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
ros_thread.start()
sys.exit(app.exec())
"""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
