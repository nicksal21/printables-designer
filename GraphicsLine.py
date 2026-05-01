"""
Canvas view and graphics items
"""

from PyQt6.QtWidgets import (
    QGraphicsLineItem, QGraphicsItem,
    QGraphicsEllipseItem
)
from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QPen, QBrush, QColor

from models import (
    LineElement
)

class GraphicsLine(QGraphicsLineItem):
    """Graphics item for lines with endpoint handles"""
    
    def __init__(self, element: LineElement, parent=None):
        super().__init__(parent)
        self.element = element
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        
        # Endpoint handles
        self.handles = []
        self.handle_size = 8
        self.resizing = False
        self.resize_handle = None
        
        self.update_from_element()
        self.create_handles()
    
    def create_handles(self):
        """Create endpoint handles"""
        # Clear existing handles
        for handle in self.handles:
            if handle.scene():
                handle.scene().removeItem(handle)
        self.handles.clear()
        
        # Create 2 handles (endpoints)
        for i in range(2):
            handle = QGraphicsEllipseItem(-self.handle_size/2, -self.handle_size/2, 
                                         self.handle_size, self.handle_size, self)
            handle.setBrush(QBrush(QColor("#4A90E2")))
            handle.setPen(QPen(QColor("#FFFFFF"), 1))
            handle.setZValue(1000)
            self.handles.append(handle)
        
        self.update_handle_positions()
    
    def update_handle_positions(self):
        """Update positions of endpoint handles"""
        if len(self.handles) != 2:
            return
        
        line = self.line()
        self.handles[0].setPos(line.x1(), line.y1())
        self.handles[1].setPos(line.x2(), line.y2())
    
    def itemChange(self, change, value):
        """Handle item changes"""
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            for handle in self.handles:
                handle.setVisible(value)
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self.update_element()
            if self.scene():
                view = self.scene().views()[0] if self.scene().views() else None
                if view and hasattr(view, 'element_changed'):
                    view.element_changed.emit()
        return super().itemChange(change, value)
    
    def mousePressEvent(self, event):
        """Handle mouse press for resizing"""
        click_pos = event.pos()
        for i, handle in enumerate(self.handles):
            if handle.isVisible():
                handle_pos = handle.pos()
                handle_rect = QRectF(
                    handle_pos.x() - self.handle_size,
                    handle_pos.y() - self.handle_size,
                    self.handle_size * 2, 
                    self.handle_size * 2
                )
                if handle_rect.contains(click_pos):
                    self.resizing = True
                    self.resize_handle = i
                    event.accept()
                    return
        
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for resizing"""
        if self.resizing and self.resize_handle is not None:
            pos = event.pos()
            line = self.line()
            
            if self.resize_handle == 0:  # Start point
                self.setLine(pos.x(), pos.y(), line.x2(), line.y2())
            elif self.resize_handle == 1:  # End point
                self.setLine(line.x1(), line.y1(), pos.x(), pos.y())
            
            self.update_handle_positions()
            self.update_element()
            
            if self.scene():
                view = self.scene().views()[0] if self.scene().views() else None
                if view and hasattr(view, 'element_changed'):
                    view.element_changed.emit()
            
            event.accept()
        else:
            super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        if self.resizing:
            self.resizing = False
            self.resize_handle = None
            event.accept()
        else:
            super().mouseReleaseEvent(event)
    
    def update_from_element(self):
        """Update graphics from element data"""
        elem = self.element
        self.setLine(0, 0, elem.x2 - elem.x, elem.y2 - elem.y)
        pen = QPen(QColor(elem.line_color), elem.line_width, elem.line_style)
        self.setPen(pen)
        self.setPos(elem.x, elem.y)
        self.setRotation(elem.rotation)
        self.update_handle_positions()
    
    def update_element(self):
        """Update element from graphics"""
        line = self.line()
        self.element.x = self.pos().x()
        self.element.y = self.pos().y()
        self.element.x2 = self.pos().x() + line.x2()
        self.element.y2 = self.pos().y() + line.y2()
        self.element.rotation = self.rotation()
