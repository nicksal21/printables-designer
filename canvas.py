"""
Canvas view and graphics items
"""

from typing import Optional, Tuple
from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsItem
)
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor

from models import (
    DesignElement, RectangleElement, TextElement, LineElement,
    TableElement, HeaderElement, DividerElement, PageSize, PageOrientation
)
from settings import Settings
from GraphicsRectangle import GraphicsRectangle
from GraphicsText import GraphicsText
from GraphicsLine import GraphicsLine
from GraphicsTable import GraphicsTable


class CanvasView(QGraphicsView):
    """Custom graphics view with grid and snap functionality"""
    
    element_selected = pyqtSignal(object)
    element_changed = pyqtSignal()
    cell_selected = pyqtSignal(object, object)  # Add this line
    
    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        
        self.page_width = 8.5 * 96  # US Letter width in pixels (96 DPI)
        self.page_height = 11 * 96   # US Letter height in pixels
        self.orientation = PageOrientation.PORTRAIT
        
        self.graphics_elements = []
        
        self.update_scene_rect()
        self.setBackgroundBrush(QBrush(QColor("#DDDDDD")))
    
    def update_scene_rect(self):
        """Update scene rectangle based on page size"""
        if self.orientation == PageOrientation.LANDSCAPE:
            width, height = self.page_height, self.page_width
        else:
            width, height = self.page_width, self.page_height
        
        self.scene.setSceneRect(0, 0, width, height)
    
    def set_page_size(self, page_size: PageSize, orientation: PageOrientation):
        """Set the page size and orientation"""
        self.page_width = page_size.width * 96
        self.page_height = page_size.height * 96
        self.orientation = orientation
        self.update_scene_rect()
        self.viewport().update()
    
    def drawBackground(self, painter: QPainter, rect: QRectF):
        """Draw background with grid"""
        super().drawBackground(painter, rect)
        
        # Draw page background
        page_rect = self.scene.sceneRect()
        painter.fillRect(page_rect, QBrush(QColor("#FFFFFF")))
        
        # Draw grid if enabled
        if self.settings.grid_enabled:
            self.draw_grid(painter, page_rect)
    
    def draw_grid(self, painter: QPainter, rect: QRectF):
        """Draw grid based on settings"""
        grid_spacing = self.get_grid_spacing_pixels()
        
        pen = QPen(QColor("#E0E0E0"), 0.5, Qt.PenStyle.DotLine)
        painter.setPen(pen)
        
        # Vertical lines
        x = 0
        while x <= rect.width():
            painter.drawLine(QPointF(x, 0), QPointF(x, rect.height()))
            x += grid_spacing
        
        # Horizontal lines
        y = 0
        while y <= rect.height():
            painter.drawLine(QPointF(0, y), QPointF(rect.width(), y))
            y += grid_spacing
    
    def get_grid_spacing_pixels(self) -> float:
        """Get grid spacing in pixels"""
        from models import GridUnit
        
        if self.settings.grid_unit == GridUnit.PIXELS:
            return self.settings.grid_spacing
        elif self.settings.grid_unit == GridUnit.INCHES_16TH:
            return (self.settings.grid_spacing / 16.0) * 96  # 96 DPI
        elif self.settings.grid_unit == GridUnit.MILLIMETERS:
            return (self.settings.grid_spacing / 25.4) * 96
        return 10
    
    def snap_to_grid(self, pos: QPointF) -> QPointF:
        """Snap position to grid"""
        if not self.settings.grid_enabled:
            return pos
        
        grid_spacing = self.get_grid_spacing_pixels()
        x = round(pos.x() / grid_spacing) * grid_spacing
        y = round(pos.y() / grid_spacing) * grid_spacing
        return QPointF(x, y)
    
    def add_element(self, element: DesignElement) -> Optional[QGraphicsItem]:
        """Add an element to the canvas"""
        graphics_item = None
        
        if isinstance(element, TableElement):
            graphics_item = GraphicsTable(element)
        elif isinstance(element, RectangleElement):
            graphics_item = GraphicsRectangle(element)
        elif isinstance(element, (TextElement, HeaderElement)):
            graphics_item = GraphicsText(element)
        elif isinstance(element, (LineElement, DividerElement)):
            graphics_item = GraphicsLine(element)
        
        if graphics_item:
            self.scene.addItem(graphics_item)
            self.graphics_elements.append((element, graphics_item))
            return graphics_item
        
        return None
    
    def get_selected_element(self) -> Optional[Tuple[DesignElement, QGraphicsItem]]:
        """Get currently selected element"""
        selected_items = self.scene.selectedItems()
        if selected_items:
            for elem, graphics in self.graphics_elements:
                if graphics == selected_items[0]:
                    return elem, graphics
        return None
    
    def remove_selected(self):
        """Remove selected element"""
        selected_items = self.scene.selectedItems()
        for item in selected_items:
            for i, (elem, graphics) in enumerate(self.graphics_elements):
                if graphics == item:
                    self.scene.removeItem(graphics)
                    self.graphics_elements.pop(i)
                    break
    
    def clear_canvas(self):
        """Clear all elements"""
        for elem, graphics in self.graphics_elements:
            self.scene.removeItem(graphics)
        self.graphics_elements.clear()