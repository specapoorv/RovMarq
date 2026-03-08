import numpy as np
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QGroupBox,
)
from PySide6.QtCore import Qt


# ── Control panel (read-only) ─────────────────────────────────────────────────
class AngleViewWidget(QWidget):
    JOINT_NAMES = [
        "Base (Z)",
        "Shoulder (Y)",
        "Elbow (Y)",
        "Wrist Pitch (Y)",
        "Wrist Roll (Z)",
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.value_labels = []

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel("Joint Angles")
        title.setStyleSheet(
            "color: #cdd9e5; font-size: 14px; font-weight: bold; padding: 4px 0;"
        )
        layout.addWidget(title)

        for name in self.JOINT_NAMES:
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

            val_label = QLabel("0.00°")
            val_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            val_label.setStyleSheet(
                "color: #58a6ff; font-size: 18px; font-family: monospace; font-weight: bold;"
            )
            row.addWidget(val_label)
            layout.addWidget(box)
            self.value_labels.append(val_label)

        layout.addStretch()

    def set_angles(self, angles_deg):
        """
        Call this from your ROS2 topic callback (via Qt signal).
        angles_rad: list of floats in radians
        """
        for i, deg in enumerate(angles_deg):
            self.value_labels[i].setText(f"{deg:.2f}°")
