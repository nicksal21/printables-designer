"""
Canvas view and graphics items
"""

from PyQt6.QtGui import QPen, QBrush, QColor

from models import (
    RectangleElement
)

from GraphicsElement import GraphicsElement

class GraphicsRectangle(GraphicsElement):
    """Graphics item for rectangles"""
    
    def __init__(self, element: RectangleElement, parent=None):
        super().__init__(element, parent)
        self.update_appearance()
    
    def update_appearance(self):
        """Update visual appearance"""
        elem = self.element
        pen = QPen(QColor(elem.border_color), elem.border_width, elem.border_style)
        brush = QBrush(QColor(elem.fill_color))
        self.setPen(pen)
        self.setBrush(brush)