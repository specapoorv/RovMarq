import os

os.environ["PYQTGRAPH_QT_LIB"] = "PySide6"  # must be before pyqtgraph import

import numpy as np
import pyqtgraph.opengl as gl
from PySide6.QtGui import QColor


# ── Arm definition ────────────────────────────────────────────────────────────
# Only the 3 links that have physical length — roll/pitch are pure rotations
LINKS = [
    {"length": 0.0, "axis": "z"},  # Joint 0 — base (Z)
    {"length": 0.30, "axis": "y"},  # Joint 1 — shoulder (Y)
    {"length": 0.25, "axis": "y"},  # Joint 2 — elbow (Y)
]
N_JOINTS = len(LINKS)
SCALE = 300

# Triangle gripper dimensions (world units)
GRIPPER_SIZE = 18  # length of each finger


# ── Math helpers ──────────────────────────────────────────────────────────────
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


ROT = {"y": rot_y, "z": rot_z}


def forward_kinematics(angles_rad):
    """Returns (final_transform, segments) for the 3 arm links."""
    T = np.eye(4)
    segments = []
    for i, link in enumerate(LINKS):
        origin = T[:3, 3].copy()
        T = T @ ROT[link["axis"]](angles_rad[i])
        T = T @ translate(0, 0, link["length"] * SCALE)
        end = T[:3, 3].copy()
        segments.append((origin, end))
    return T, segments


class RoverArmWidget(gl.GLViewWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCameraPosition(distance=350, elevation=25, azimuth=45)
        self.setBackgroundColor(QColor(20, 20, 25))

        # Grid
        grid = gl.GLGridItem()
        grid.setSize(400, 400)
        grid.setSpacing(40, 40)
        grid.setColor((255, 255, 255, 30))
        self.addItem(grid)

        # Axis indicators
        for vec, color in [
            ([60, 0, 0], (220, 60, 60, 180)),
            ([0, 60, 0], (60, 220, 60, 180)),
            ([0, 0, 60], (60, 120, 220, 180)),
        ]:
            self.addItem(
                gl.GLLinePlotItem(
                    pos=np.array([[0, 0, 0], vec], dtype=float),
                    color=color,
                    width=2,
                    antialias=True,
                )
            )

        # Link visuals
        colors = [
            (0.0, 0.0, 0.0, 0.0),  # base — invisible (zero length)
            (1.0, 0.5, 0.0, 1.0),  # shoulder — orange
            (0.5, 0.5, 0.5, 1.0),  # elbow — gray
        ]
        self._link_lines = []
        self._joint_spheres = []
        for i in range(N_JOINTS):
            self._link_lines.append(
                gl.GLLinePlotItem(
                    pos=np.zeros((2, 3)),
                    color=colors[i],
                    width=6 - i * 1.0,
                    antialias=True,
                )
            )
            self.addItem(self._link_lines[-1])

            self._joint_spheres.append(
                gl.GLScatterPlotItem(
                    pos=np.zeros((1, 3)), color=colors[i], size=10 - i, pxMode=True
                )
            )
            self.addItem(self._joint_spheres[-1])

        # End-effector dot
        self._ee = gl.GLScatterPlotItem(
            pos=np.zeros((1, 3)), color=(1.0, 1.0, 1.0, 1.0), size=8, pxMode=True
        )
        self.addItem(self._ee)

        # Triangle gripper — 3 edges: left, right, base
        gripper_color = (0.85, 0.85, 0.85, 1.0)
        self._gripper_left = gl.GLLinePlotItem(
            pos=np.zeros((2, 3)), color=gripper_color, width=3, antialias=True
        )
        self._gripper_right = gl.GLLinePlotItem(
            pos=np.zeros((2, 3)), color=gripper_color, width=3, antialias=True
        )
        self._gripper_base = gl.GLLinePlotItem(
            pos=np.zeros((2, 3)), color=gripper_color, width=3, antialias=True
        )
        self.addItem(self._gripper_left)
        self.addItem(self._gripper_right)
        self.addItem(self._gripper_base)

        self.update_arm([0.0] * 6)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resizeGL(self.width(), self.height())
        self.update()

    def update_arm(self, angles_deg):
        """
        angles_deg: [base, shoulder, elbow, gripper_roll, gripper_pitch, gripper_open]
        gripper_roll and gripper_pitch orient the triangle — no new link length.
        gripper_open is received but doesn't affect the 3D view.
        """
        base, shoulder, elbow = angles_deg[0], angles_deg[1], angles_deg[2]
        gripper_roll = angles_deg[3] if len(angles_deg) > 3 else 0.0
        gripper_pitch = angles_deg[4] if len(angles_deg) > 4 else 0.0
        gripper_open = angles_deg[5] if len(angles_deg) > 5 else 0.0

        arm_angles_rad = np.radians([base, shoulder, elbow])
        final_T, segments = forward_kinematics(arm_angles_rad)

        # Update arm links and spheres
        for i, (origin, end) in enumerate(segments):
            self._link_lines[i].setData(pos=np.array([origin, end]))
            self._joint_spheres[i].setData(pos=origin.reshape(1, 3))

        tip = segments[-1][1]
        self._ee.setData(pos=tip.reshape(1, 3))

        # Apply gripper roll then pitch as pure rotations on top of arm FK
        T_gripper = (
            final_T @ rot_z(np.radians(gripper_roll)) @ rot_y(np.radians(gripper_pitch))
        )

        local_x = T_gripper[:3, 0]  # sideways axis
        local_z = T_gripper[:3, 2]  # forward axis (finger direction when closed)

        # Each finger pivots half the open angle to its side about local_x
        half_open = np.radians(gripper_open / 2.0)

        # Rotate local_z by +half_open and -half_open about local_x
        # Using Rodrigues' rotation formula: v_rot = v*cos(a) + (k x v)*sin(a) + k*(k.v)*(1-cos(a))
        # where k = local_x (unit axis), v = local_z
        def rotate_about_axis(v, axis, angle):
            c, s = np.cos(angle), np.sin(angle)
            return v * c + np.cross(axis, v) * s + axis * np.dot(axis, v) * (1 - c)

        left_dir = rotate_about_axis(local_z, local_x, half_open)
        right_dir = rotate_about_axis(local_z, local_x, -half_open)

        finger_left = tip + left_dir * GRIPPER_SIZE
        finger_right = tip + right_dir * GRIPPER_SIZE

        self._gripper_left.setData(pos=np.array([tip, finger_left]))
        self._gripper_right.setData(pos=np.array([tip, finger_right]))
        self._gripper_base.setData(pos=np.array([finger_left, finger_right]))
