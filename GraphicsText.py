"""
Canvas view and graphics items
"""

from PyQt6.QtWidgets import (
    QGraphicsRectItem, 
    QGraphicsItem,
    QGraphicsEllipseItem, QGraphicsPolygonItem,
    QGraphicsTextItem
)
from PyQt6.QtCore import Qt, QRectF, QPointF, QLineF
from PyQt6.QtGui import QPen, QBrush, QColor, QFont, QPolygonF

from models import (
    TextElement
)

class GraphicsText(QGraphicsRectItem):
    """Graphics item for text with a rectangular container"""
    
    def __init__(self, element: TextElement, parent=None):
        super().__init__(parent)
        self.element = element
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        
        # Create text item as a child with lower z-value
        self.text_item = QGraphicsTextItem(self)
        self.text_item.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        self.text_item.document().contentsChanged.connect(self.on_text_changed)
        self.text_item.setZValue(-1)  # Put text below handles
        
        # Resize handles
        self.handles = []
        self.handle_size = 8
        self.resizing = False
        self.resize_handle = None
        
        # Rotation handle
        self.rotation_handle = None
        self.rotation_handle_opposite = None
        self.rotation_center_handle = None
        self.rotating = False
        self.rotating_opposite = False
        self.moving_rotation_center = False
        
        # Store custom rotation center offset from element center
        self.rotation_center_offset = QPointF(0, 0)
        
        # Flag to prevent recursive updates
        self._updating = False
        
        self.update_from_element()
        self.create_handles()
    
    def create_handles(self):
        """Create resize and rotation handles"""
        # Clear existing handles
        for handle in self.handles:
            if handle.scene():
                handle.scene().removeItem(handle)
        self.handles.clear()
        
        if self.rotation_handle and self.rotation_handle.scene():
            self.rotation_handle.scene().removeItem(self.rotation_handle)
        if hasattr(self, 'rotation_handle_opposite') and self.rotation_handle_opposite and self.rotation_handle_opposite.scene():
            self.rotation_handle_opposite.scene().removeItem(self.rotation_handle_opposite)
        if self.rotation_center_handle and self.rotation_center_handle.scene():
            self.rotation_center_handle.scene().removeItem(self.rotation_center_handle)
        
        # Create 8 resize handles (corners and midpoints)
        for i in range(8):
            handle = QGraphicsEllipseItem(-self.handle_size/2, -self.handle_size/2, 
                                         self.handle_size, self.handle_size, self)
            handle.setBrush(QBrush(QColor("#4A90E2")))
            handle.setPen(QPen(QColor("#FFFFFF"), 1))
            handle.setZValue(1000)  # Ensure handles are above text
            handle.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
            self.handles.append(handle)
        
        # Create rotation handle (diamond shape at top)
        diamond = QPolygonF([
            QPointF(0, -self.handle_size),
            QPointF(self.handle_size, 0),
            QPointF(0, self.handle_size),
            QPointF(-self.handle_size, 0)
        ])
        self.rotation_handle = QGraphicsPolygonItem(diamond, self)
        self.rotation_handle.setBrush(QBrush(QColor("#E24A4A")))
        self.rotation_handle.setPen(QPen(QColor("#FFFFFF"), 1))
        self.rotation_handle.setZValue(1001)  # Above everything
        self.rotation_handle.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        
        # Create opposite rotation handle (smaller diamond shape)
        smaller_handle_size = self.handle_size * 0.75
        diamond_opposite = QPolygonF([
            QPointF(0, -smaller_handle_size),
            QPointF(smaller_handle_size, 0),
            QPointF(0, smaller_handle_size),
            QPointF(-smaller_handle_size, 0)
        ])
        self.rotation_handle_opposite = QGraphicsPolygonItem(diamond_opposite, self)
        self.rotation_handle_opposite.setBrush(QBrush(QColor("#E24A4A")))
        self.rotation_handle_opposite.setPen(QPen(QColor("#FFFFFF"), 1))
        self.rotation_handle_opposite.setZValue(1001)  # Above everything
        self.rotation_handle_opposite.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        
        # Create rotation center handle (cross shape)
        cross = QPolygonF([
            QPointF(-self.handle_size/2, -1),
            QPointF(-1, -1),
            QPointF(-1, -self.handle_size/2),
            QPointF(1, -self.handle_size/2),
            QPointF(1, -1),
            QPointF(self.handle_size/2, -1),
            QPointF(self.handle_size/2, 1),
            QPointF(1, 1),
            QPointF(1, self.handle_size/2),
            QPointF(-1, self.handle_size/2),
            QPointF(-1, 1),
            QPointF(-self.handle_size/2, 1)
        ])
        self.rotation_center_handle = QGraphicsPolygonItem(cross, self)
        self.rotation_center_handle.setBrush(QBrush(QColor("#4AE24A")))
        self.rotation_center_handle.setPen(QPen(QColor("#FFFFFF"), 1))
        self.rotation_center_handle.setZValue(1002)  # Highest z-value
        self.rotation_center_handle.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        
        self.update_handle_positions()
    
    def update_handle_positions(self):
        """Update positions of all handles"""
        if not self.handles:
            return
        
        rect = self.rect()
        positions = [
            (rect.left(), rect.top()),      # Top-left
            (rect.center().x(), rect.top()), # Top-center
            (rect.right(), rect.top()),     # Top-right
            (rect.right(), rect.center().y()), # Right-center
            (rect.right(), rect.bottom()),  # Bottom-right
            (rect.center().x(), rect.bottom()), # Bottom-center
            (rect.left(), rect.bottom()),   # Bottom-left
            (rect.left(), rect.center().y())  # Left-center
        ]
        
        for handle, pos in zip(self.handles, positions):
            handle.setPos(pos[0], pos[1])
        
        # Position rotation center handle at transform origin
        if self.rotation_center_handle and self.rotation_handle and self.rotation_handle_opposite:
            origin = rect.center() + self.rotation_center_offset
            self.rotation_center_handle.setPos(origin)
            self.rotation_handle.setPos(origin.x(), origin.y() - 20)
            self.rotation_handle_opposite.setPos(origin.x(), origin.y() + 20)
    
    def update_text_layout(self):
        """Update text item to fit within the rectangle"""
        if self._updating:
            return
            
        self._updating = True
        rect = self.rect()
        
        # Set text width to match rectangle width (with some padding)
        padding = 4
        self.text_item.setTextWidth(rect.width() - padding * 2)
        
        # Position text with padding
        self.text_item.setPos(rect.left() + padding, rect.top() + padding)
        
        # Adjust rectangle height to match text height if text is taller
        text_rect = self.text_item.boundingRect()
        if text_rect.height() + padding * 2 > rect.height():
            self.setRect(0, 0, rect.width(), text_rect.height() + padding * 2)
            self.update_handle_positions()
            self.update_element()
        
        self._updating = False
    
    def resize_to_text(self):
        """Resize rectangle to fit the text content"""
        if self._updating:
            return
            
        self._updating = True
        padding = 4
        text_rect = self.text_item.boundingRect()
        
        # Update rectangle to fit text
        self.setRect(0, 0, 
                    max(text_rect.width() + padding * 2, 50),  # Minimum width of 50
                    max(text_rect.height() + padding * 2, 20))  # Minimum height of 20
        
        self.update_handle_positions()
        self.update_element()
        self._updating = False
    
    def itemChange(self, change, value):
        """Handle item changes"""
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            # Show/hide handles based on selection
            for handle in self.handles:
                handle.setVisible(value)
            if self.rotation_handle:
                self.rotation_handle.setVisible(value)
            if self.rotation_handle_opposite:
                self.rotation_handle_opposite.setVisible(value)
            if self.rotation_center_handle:
                self.rotation_center_handle.setVisible(value)
            # Show/hide rectangle border based on selection
            if value:
                self.setPen(QPen(QColor("#CCCCCC"), 1, Qt.PenStyle.DashLine))
            else:
                self.setPen(QPen(Qt.PenStyle.NoPen))  # Hide border when not selected
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            # Update element position and notify property panel
            self.update_element()
            if self.scene():
                # Emit signal to update property panel
                view = self.scene().views()[0] if self.scene().views() else None
                if view and hasattr(view, 'element_changed'):
                    view.element_changed.emit()
        return super().itemChange(change, value)
    
    def mousePressEvent(self, event):
        """Handle mouse press for resizing and rotation"""
        click_pos = event.pos()
        
        # Check rotation center handle first (highest priority)
        if self.rotation_center_handle and self.rotation_center_handle.isVisible():
            center_pos = self.rotation_center_handle.pos()
            dist_to_center = (click_pos - center_pos).manhattanLength()
            if dist_to_center <= self.handle_size * 2:
                self.moving_rotation_center = True
                self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
                event.accept()
                return
        
        # Check rotation handle
        if self.rotation_handle and self.rotation_handle.isVisible():
            rot_pos = self.rotation_handle.pos()
            dist_to_rot = (click_pos - rot_pos).manhattanLength()
            if dist_to_rot <= self.handle_size * 2:
                self.rotating = True
                self.rotating_opposite = False
                self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
                
                # Set transform origin when starting rotation, with position compensation
                rect = self.rect()
                new_origin = rect.center() + self.rotation_center_offset
                
                # Get a reference point in scene coordinates before changing origin
                ref_point = self.mapToScene(rect.center())
                
                # Set the new transform origin
                self.setTransformOriginPoint(new_origin)
                
                # Get the same reference point in scene coordinates after changing origin
                new_ref_point = self.mapToScene(rect.center())
                
                # Compensate for the position shift
                offset = ref_point - new_ref_point
                self.setPos(self.pos() + offset)
                
                event.accept()
                return
        
        # Check opposite rotation handle
        if self.rotation_handle_opposite and self.rotation_handle_opposite.isVisible():
            rot_pos_opp = self.rotation_handle_opposite.pos()
            dist_to_rot_opp = (click_pos - rot_pos_opp).manhattanLength()
            if dist_to_rot_opp <= self.handle_size * 2:
                self.rotating = True
                self.rotating_opposite = True
                self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
                
                # Set transform origin when starting rotation, with position compensation
                rect = self.rect()
                new_origin = rect.center() + self.rotation_center_offset
                
                # Get a reference point in scene coordinates before changing origin
                ref_point = self.mapToScene(rect.center())
                
                # Set the new transform origin
                self.setTransformOriginPoint(new_origin)
                
                # Get the same reference point in scene coordinates after changing origin
                new_ref_point = self.mapToScene(rect.center())
                
                # Compensate for the position shift
                offset = ref_point - new_ref_point
                self.setPos(self.pos() + offset)
                
                event.accept()
                return
        
        # Check resize handles
        for i, handle in enumerate(self.handles):
            if handle.isVisible():
                handle_pos = handle.pos()
                dist_to_handle = (click_pos - handle_pos).manhattanLength()
                if dist_to_handle <= self.handle_size * 2:
                    self.resizing = True
                    self.resize_handle = i
                    self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
                    event.accept()
                    return
        
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for resizing, rotation, and moving rotation center"""
        if self.moving_rotation_center:
            # Move the rotation center - only update offset and handle positions
            new_center = event.pos()
            rect = self.rect()
            self.rotation_center_offset = new_center - rect.center()
            # Don't call setTransformOriginPoint here! Just update visual handles
            origin = rect.center() + self.rotation_center_offset
            self.rotation_center_handle.setPos(origin)
            self.rotation_handle.setPos(origin.x(), origin.y() - 20)
            self.rotation_handle_opposite.setPos(origin.x(), origin.y() + 20)
            event.accept()
            return
        
        if self.rotating:
            # Calculate rotation angle
            center = self.transformOriginPoint()
            center_scene = self.mapToScene(center)
            mouse_scene = self.mapToScene(event.pos())
            
            angle = QLineF(center_scene, mouse_scene).angle()
            
            # If using opposite handle, add 180 degrees to the angle
            if self.rotating_opposite:
                angle = (angle + 180) % 360
            
            self.setRotation(90 - angle)
            self.update_element()
            
            # Emit change signal
            if self.scene():
                view = self.scene().views()[0] if self.scene().views() else None
                if view and hasattr(view, 'element_changed'):
                    view.element_changed.emit()
            
            event.accept()
            return
        
        if self.resizing and self.resize_handle is not None:
            pos = event.pos()
            rect = self.rect()
            
            # Handle resizing based on which handle is being dragged
            if self.resize_handle == 0:  # Top-left
                new_width = rect.right() - pos.x()
                new_height = rect.bottom() - pos.y()
                if new_width > 50 and new_height > 20:
                    delta_x = rect.left() - pos.x()
                    delta_y = rect.top() - pos.y()
                    self.setRect(pos.x(), pos.y(), new_width, new_height)
                    self.setPos(self.pos().x() - delta_x, self.pos().y() - delta_y)
            elif self.resize_handle == 1:  # Top-center
                new_height = rect.bottom() - pos.y()
                if new_height > 20:
                    delta_y = rect.top() - pos.y()
                    self.setRect(rect.left(), pos.y(), rect.width(), new_height)
                    self.setPos(self.pos().x(), self.pos().y() - delta_y)
            elif self.resize_handle == 2:  # Top-right
                new_width = pos.x() - rect.left()
                new_height = rect.bottom() - pos.y()
                if new_width > 50 and new_height > 20:
                    delta_y = rect.top() - pos.y()
                    self.setRect(rect.left(), pos.y(), new_width, new_height)
                    self.setPos(self.pos().x(), self.pos().y() - delta_y)
            elif self.resize_handle == 3:  # Right-center
                new_width = pos.x() - rect.left()
                if new_width > 50:
                    self.setRect(rect.left(), rect.top(), new_width, rect.height())
            elif self.resize_handle == 4:  # Bottom-right
                new_width = pos.x() - rect.left()
                new_height = pos.y() - rect.top()
                if new_width > 50 and new_height > 20:
                    self.setRect(rect.left(), rect.top(), new_width, new_height)
            elif self.resize_handle == 5:  # Bottom-center
                new_height = pos.y() - rect.top()
                if new_height > 20:
                    self.setRect(rect.left(), rect.top(), rect.width(), new_height)
            elif self.resize_handle == 6:  # Bottom-left
                new_width = rect.right() - pos.x()
                new_height = pos.y() - rect.top()
                if new_width > 50 and new_height > 20:
                    delta_x = rect.left() - pos.x()
                    self.setRect(pos.x(), rect.top(), new_width, new_height)
                    self.setPos(self.pos().x() - delta_x, self.pos().y())
            elif self.resize_handle == 7:  # Left-center
                new_width = rect.right() - pos.x()
                if new_width > 50:
                    delta_x = rect.left() - pos.x()
                    self.setRect(pos.x(), rect.top(), new_width, rect.height())
                    self.setPos(self.pos().x() - delta_x, self.pos().y())
            
            # Update text layout to fit new size
            self.update_text_layout()
            
            # Update transform origin to maintain custom offset
            self.update_transform_origin()
            
            self.update_handle_positions()
            self.update_element()
            
            # Emit change signal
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
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            event.accept()
        elif self.rotating:
            self.rotating = False
            self.rotating_opposite = False
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            event.accept()
        elif self.moving_rotation_center:
            self.moving_rotation_center = False
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            event.accept()
        else:
            super().mouseReleaseEvent(event)
    
    def mouseDoubleClickEvent(self, event):
        """Enable text editing on double-click"""
        self.text_item.setTextInteractionFlags(Qt.TextInteractionFlag.TextEditorInteraction)
        self.text_item.setFocus()
        event.accept()
    
    def update_transform_origin(self):
        """Update transform origin point based on current offset"""
        rect = self.rect()
        origin = rect.center() + self.rotation_center_offset
        self.setTransformOriginPoint(origin)
    
    def on_text_changed(self):
        """Handle text content changes"""
        if self._updating:
            return
            
        self.element.text = self.text_item.toPlainText()
        
        # Resize rectangle to fit text
        self.resize_to_text()
        
        if self.scene():
            view = self.scene().views()[0] if self.scene().views() else None
            if view and hasattr(view, 'element_changed'):
                view.element_changed.emit()
    
    def update_from_element(self):
        """Update graphics from element data"""
        if self._updating:
            return
            
        self._updating = True
        elem = self.element
        
        # Update text first
        self.text_item.document().blockSignals(True)
        self.text_item.setPlainText(elem.text)
        self.text_item.document().blockSignals(False)
        
        # Update font
        font = QFont(elem.font_family, elem.font_size)
        font.setBold(elem.font_bold)
        font.setItalic(elem.font_italic)
        self.text_item.setFont(font)
        self.text_item.setDefaultTextColor(QColor(elem.text_color))
        
        # Update rectangle to fit text
        padding = 4
        self.text_item.setTextWidth(-1)  # Reset text width to get natural size
        text_rect = self.text_item.boundingRect()
        
        # Use element dimensions if they're larger than text, otherwise fit to text
        width = max(elem.width, text_rect.width() + padding * 2)
        height = max(elem.height, text_rect.height() + padding * 2)
        
        self.setRect(0, 0, width, height)
        self.setPos(elem.x, elem.y)
        self.setRotation(elem.rotation)
        
        # Update rectangle appearance
        if self.isSelected():
            self.setPen(QPen(QColor("#CCCCCC"), 1, Qt.PenStyle.DashLine))
        else:
            self.setPen(QPen(Qt.PenStyle.NoPen))
        self.setBrush(QBrush(QColor(255, 255, 255, 0)))  # Transparent
        
        # Update text layout
        self.text_item.setTextWidth(width - padding * 2)
        self.text_item.setPos(padding, padding)
        
        # Maintain custom rotation center offset
        self.update_transform_origin()
        
        self.update_handle_positions()
        
        self._updating = False
    
    def update_element(self):
        """Update element from graphics"""
        if self._updating:
            return
            
        self.element.x = self.pos().x()
        self.element.y = self.pos().y()
        self.element.width = self.rect().width()
        self.element.height = self.rect().height()
        self.element.rotation = self.rotation()
        self.element.text = self.text_item.toPlainText()
    
    def focusOutEvent(self, event):
        """Handle focus loss"""
        if self.text_item.textInteractionFlags() == Qt.TextInteractionFlag.TextEditorInteraction:
            self.text_item.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        super().focusOutEvent(event)