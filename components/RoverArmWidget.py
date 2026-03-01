# Import the QWidget to start defining custom widget
from PySide6.QtWidgets import QWidget
# Import the GUI elements that will enable me in making the visuals of links and joints
from PySide6.QtGui import QPainter, QPen, QBrush, QColor
# Import to get access to the Qt namespace and QPointF, floating point coordinates
from PySide6.QtCore import Qt, QPointF
import math

class RoverArmWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.arm_outbuff = [0] * 6                  # The outbuff recieved from the ROS2 message             
        self.link_lengths = [100, 100, 30]          # Shoulder link, elbow link, "bevel" link
        self.color = QColor(227, 30, 3)             # The orange colour used all over the GUI
        self.angles = [0, 0, 0]                     # Just the angles of the three links

    
    def set_angles(self, angles):
        self.angles = angles
        self.update()

    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 1. Setup Coordinates: Move (0,0) to the bottom center
        width, height = self.width(), self.height()
        base_x, base_y = width // 2 , height - 30
        
        # 2. Draw the Base (the rectangle at the bottom)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(self.color))
        painter.drawRect(base_x - 15, base_y, 30, 15)

        # 3. Calculate and Draw Segments
        current_pos = QPointF(base_x, base_y)
        cumulative_angle = 0
        
        pen = QPen(self.color, 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)

        for angle, length in zip(self.angles, self.link_lengths):
            cumulative_angle += angle
            # Trig: x = cos(theta), y = sin(theta). 
            # Note: Qt's Y-axis is inverted (down is positive)
            rad = math.radians(cumulative_angle - 90) # -90 to make 0deg "Up"
            next_x = current_pos.x() + length * math.cos(rad)
            next_y = current_pos.y() + length * math.sin(rad)
            next_pos = QPointF(next_x, next_y)

            # Draw the bone
            painter.drawLine(current_pos, next_pos)
            
            # Draw the joint (the circle)
            painter.setBrush(QBrush(self.color))
            painter.drawEllipse(next_pos, 4, 4)
            
            current_pos = next_pos
        