import sys
import json
import os
from dataclasses import dataclass, asdict
from typing import List, Optional, Tuple
from enum import Enum

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsTextItem,
    QGraphicsLineItem, QToolBar, QDockWidget, QColorDialog, QFontDialog,
    QSpinBox, QDoubleSpinBox, QComboBox, QLabel, QPushButton, QFileDialog,
    QMessageBox, QFormLayout, QGroupBox, QCheckBox, QDialog, QDialogButtonBox,
    QGraphicsItem, QMenu
)
from PyQt6.QtCore import Qt, QRectF, QPointF, QLineF, pyqtSignal
from PyQt6.QtGui import (
    QPen, QBrush, QColor, QFont, QPainter, QAction, QKeySequence,
    QTransform, QPageSize, QPageLayout
)
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog

from reportlab.lib.pagesizes import letter, A4, legal
from reportlab.lib.units import inch, mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors as rl_colors


class GridUnit(Enum):
    PIXELS = "Pixels"
    INCHES_16TH = "1/16 Inches"
    MILLIMETERS = "Millimeters"


class ElementType(Enum):
    RECTANGLE = "Rectangle"
    TEXT = "Text"
    LINE = "Line"
    TABLE = "Table"
    HEADER = "Header"
    DIVIDER = "Divider"


class PageOrientation(Enum):
    PORTRAIT = "Portrait"
    LANDSCAPE = "Landscape"


@dataclass
class PageSize:
    name: str
    width: float  # in inches
    height: float  # in inches


# Predefined page sizes
PAGE_SIZES = {
    "US Letter": PageSize("US Letter", 8.5, 11),
    "US Legal": PageSize("US Legal", 8.5, 14),
    "A4": PageSize("A4", 8.27, 11.69),
    "A5": PageSize("A5", 5.83, 8.27),
    "Notecard (3x5)": PageSize("Notecard (3x5)", 3, 5),
    "Notecard (4x6)": PageSize("Notecard (4x6)", 4, 6),
    "Tabloid": PageSize("Tabloid", 11, 17),
    "Custom": PageSize("Custom", 8.5, 11)
}


class Settings:
    """Application settings manager"""
    def __init__(self):
        self.config_file = os.path.expanduser("~/.stationery_designer.json")
        self.recent_colors = []
        self.recent_fonts = []
        self.grid_enabled = True
        self.grid_unit = GridUnit.INCHES_16TH
        self.grid_spacing = 1
        self.load()
    
    def load(self):
        """Load settings from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    self.recent_colors = data.get('recent_colors', [])
                    self.recent_fonts = data.get('recent_fonts', [])
                    self.grid_enabled = data.get('grid_enabled', True)
                    self.grid_unit = GridUnit(data.get('grid_unit', GridUnit.INCHES_16TH.value))
                    self.grid_spacing = data.get('grid_spacing', 1)
            except Exception as e:
                print(f"Error loading settings: {e}")
    
    def save(self):
        """Save settings to file"""
        try:
            data = {
                'recent_colors': self.recent_colors[-10:],  # Keep last 10
                'recent_fonts': self.recent_fonts[-10:],
                'grid_enabled': self.grid_enabled,
                'grid_unit': self.grid_unit.value,
                'grid_spacing': self.grid_spacing
            }
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving settings: {e}")
    
    def add_recent_color(self, color: str):
        """Add color to recent colors"""
        if color in self.recent_colors:
            self.recent_colors.remove(color)
        self.recent_colors.append(color)
        self.save()
    
    def add_recent_font(self, font: str):
        """Add font to recent fonts"""
        if font in self.recent_fonts:
            self.recent_fonts.remove(font)
        self.recent_fonts.append(font)
        self.save()


class DesignElement:
    """Base class for design elements"""
    def __init__(self, element_type: ElementType):
        self.element_type = element_type
        self.x = 0
        self.y = 0
        self.width = 100
        self.height = 100
        self.rotation = 0
    
    def to_dict(self):
        """Convert to dictionary for saving"""
        return {
            'type': self.element_type.value,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'rotation': self.rotation
        }
    
    @staticmethod
    def from_dict(data):
        """Create element from dictionary"""
        element_type = ElementType(data['type'])
        
        if element_type == ElementType.RECTANGLE:
            elem = RectangleElement()
        elif element_type == ElementType.TEXT:
            elem = TextElement()
        elif element_type == ElementType.LINE:
            elem = LineElement()
        elif element_type == ElementType.TABLE:
            elem = TableElement()
        elif element_type == ElementType.HEADER:
            elem = HeaderElement()
        elif element_type == ElementType.DIVIDER:
            elem = DividerElement()
        else:
            elem = DesignElement(element_type)
        
        elem.x = data['x']
        elem.y = data['y']
        elem.width = data['width']
        elem.height = data['height']
        elem.rotation = data['rotation']
        
        return elem


class RectangleElement(DesignElement):
    def __init__(self):
        super().__init__(ElementType.RECTANGLE)
        self.border_color = "#000000"
        self.fill_color = "#FFFFFF"
        self.border_width = 1
        self.border_style = Qt.PenStyle.SolidLine
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'border_color': self.border_color,
            'fill_color': self.fill_color,
            'border_width': self.border_width,
            'border_style': int(self.border_style)
        })
        return data


class TextElement(DesignElement):
    def __init__(self):
        super().__init__(ElementType.TEXT)
        self.text = "Text"
        self.font_family = "Arial"
        self.font_size = 12
        self.font_bold = False
        self.font_italic = False
        self.text_color = "#000000"
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'text': self.text,
            'font_family': self.font_family,
            'font_size': self.font_size,
            'font_bold': self.font_bold,
            'font_italic': self.font_italic,
            'text_color': self.text_color
        })
        return data


class LineElement(DesignElement):
    def __init__(self):
        super().__init__(ElementType.LINE)
        self.x2 = 100
        self.y2 = 0
        self.line_color = "#000000"
        self.line_width = 1
        self.line_style = Qt.PenStyle.SolidLine
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'x2': self.x2,
            'y2': self.y2,
            'line_color': self.line_color,
            'line_width': self.line_width,
            'line_style': int(self.line_style)
        })
        return data


class TableElement(DesignElement):
    def __init__(self):
        super().__init__(ElementType.TABLE)
        self.rows = 5
        self.columns = 3
        self.border_color = "#000000"
        self.border_width = 1
        self.header_fill = "#CCCCCC"
        self.cell_fill = "#FFFFFF"
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'rows': self.rows,
            'columns': self.columns,
            'border_color': self.border_color,
            'border_width': self.border_width,
            'header_fill': self.header_fill,
            'cell_fill': self.cell_fill
        })
        return data


class HeaderElement(TextElement):
    def __init__(self):
        super().__init__()
        self.element_type = ElementType.HEADER
        self.font_size = 24
        self.font_bold = True
        self.text = "Header"
        self.underline = True
    
    def to_dict(self):
        data = super().to_dict()
        data['underline'] = self.underline
        return data


class DividerElement(LineElement):
    def __init__(self):
        super().__init__()
        self.element_type = ElementType.DIVIDER
        self.line_width = 2


class GraphicsElement(QGraphicsRectItem):
    """Base graphics item for canvas elements"""
    def __init__(self, element: DesignElement, parent=None):
        super().__init__(parent)
        self.element = element
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.update_from_element()
    
    def update_from_element(self):
        """Update graphics from element data"""
        self.setRect(0, 0, self.element.width, self.element.height)
        self.setPos(self.element.x, self.element.y)
        self.setRotation(self.element.rotation)
    
    def update_element(self):
        """Update element from graphics"""
        self.element.x = self.pos().x()
        self.element.y = self.pos().y()
        self.element.width = self.rect().width()
        self.element.height = self.rect().height()
        self.element.rotation = self.rotation()


class GraphicsRectangle(GraphicsElement):
    def __init__(self, element: RectangleElement, parent=None):
        super().__init__(element, parent)
        self.update_appearance()
    
    def update_appearance(self):
        elem = self.element
        pen = QPen(QColor(elem.border_color), elem.border_width, elem.border_style)
        brush = QBrush(QColor(elem.fill_color))
        self.setPen(pen)
        self.setBrush(brush)


class GraphicsText(QGraphicsTextItem):
    def __init__(self, element: TextElement, parent=None):
        super().__init__(parent)
        self.element = element
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.update_from_element()
    
    def update_from_element(self):
        elem = self.element
        self.setPlainText(elem.text)
        font = QFont(elem.font_family, elem.font_size)
        font.setBold(elem.font_bold)
        font.setItalic(elem.font_italic)
        self.setFont(font)
        self.setDefaultTextColor(QColor(elem.text_color))
        self.setPos(elem.x, elem.y)
        self.setRotation(elem.rotation)
    
    def update_element(self):
        self.element.x = self.pos().x()
        self.element.y = self.pos().y()
        self.element.rotation = self.rotation()


class GraphicsLine(QGraphicsLineItem):
    def __init__(self, element: LineElement, parent=None):
        super().__init__(parent)
        self.element = element
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.update_from_element()
    
    def update_from_element(self):
        elem = self.element
        self.setLine(0, 0, elem.x2 - elem.x, elem.y2 - elem.y)
        pen = QPen(QColor(elem.line_color), elem.line_width, elem.line_style)
        self.setPen(pen)
        self.setPos(elem.x, elem.y)
        self.setRotation(elem.rotation)
    
    def update_element(self):
        line = self.line()
        self.element.x = self.pos().x()
        self.element.y = self.pos().y()
        self.element.x2 = self.pos().x() + line.x2()
        self.element.y2 = self.pos().y() + line.y2()
        self.element.rotation = self.rotation()


class GraphicsTable(QGraphicsRectItem):
    def __init__(self, element: TableElement, parent=None):
        super().__init__(parent)
        self.element = element
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.cell_items = []
        self.update_from_element()
    
    def update_from_element(self):
        elem = self.element
        self.setRect(0, 0, elem.width, elem.height)
        self.setPos(elem.x, elem.y)
        self.setRotation(elem.rotation)
        
        # Clear existing cells
        for item in self.cell_items:
            if item.scene():
                item.scene().removeItem(item)
        self.cell_items.clear()
        
        # Draw table cells
        cell_width = elem.width / elem.columns
        cell_height = elem.height / elem.rows
        
        pen = QPen(QColor(elem.border_color), elem.border_width)
        
        for row in range(elem.rows):
            for col in range(elem.columns):
                x = col * cell_width
                y = row * cell_height
                cell = QGraphicsRectItem(x, y, cell_width, cell_height, self)
                cell.setPen(pen)
                
                # Header row
                if row == 0:
                    cell.setBrush(QBrush(QColor(elem.header_fill)))
                else:
                    cell.setBrush(QBrush(QColor(elem.cell_fill)))
                
                self.cell_items.append(cell)
    
    def update_element(self):
        self.element.x = self.pos().x()
        self.element.y = self.pos().y()
        self.element.width = self.rect().width()
        self.element.height = self.rect().height()
        self.element.rotation = self.rotation()


class CanvasView(QGraphicsView):
    """Custom graphics view with grid and snap functionality"""
    element_selected = pyqtSignal(object)
    
    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        
        self.page_width = PAGE_SIZES["US Letter"].width * 96  # 96 DPI
        self.page_height = PAGE_SIZES["US Letter"].height * 96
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
    
    def add_element(self, element: DesignElement) -> QGraphicsItem:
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


class PropertyPanel(QDockWidget):
    """Panel for editing element properties"""
    def __init__(self, settings: Settings, parent=None):
        super().__init__("Properties", parent)
        self.settings = settings
        self.current_element = None
        self.current_graphics = None
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Position and size group
        pos_group = QGroupBox("Position && Size")
        pos_layout = QFormLayout()
        
        self.x_spin = QDoubleSpinBox()
        self.x_spin.setRange(0, 10000)
        self.x_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("X:", self.x_spin)
        
        self.y_spin = QDoubleSpinBox()
        self.y_spin.setRange(0, 10000)
        self.y_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Y:", self.y_spin)
        
        self.width_spin = QDoubleSpinBox()
        self.width_spin.setRange(1, 10000)
        self.width_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Width:", self.width_spin)
        
        self.height_spin = QDoubleSpinBox()
        self.height_spin.setRange(1, 10000)
        self.height_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Height:", self.height_spin)
        
        self.rotation_spin = QDoubleSpinBox()
        self.rotation_spin.setRange(-360, 360)
        self.rotation_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Rotation:", self.rotation_spin)
        
        pos_group.setLayout(pos_layout)
        layout.addWidget(pos_group)
        
        # Style group
        style_group = QGroupBox("Style")
        style_layout = QFormLayout()
        
        self.border_color_btn = QPushButton("Choose Color")
        self.border_color_btn.clicked.connect(self.choose_border_color)
        style_layout.addRow("Border Color:", self.border_color_btn)
        
        self.fill_color_btn = QPushButton("Choose Color")
        self.fill_color_btn.clicked.connect(self.choose_fill_color)
        style_layout.addRow("Fill Color:", self.fill_color_btn)
        
        self.border_width_spin = QSpinBox()
        self.border_width_spin.setRange(0, 50)
        self.border_width_spin.valueChanged.connect(self.on_property_changed)
        style_layout.addRow("Border Width:", self.border_width_spin)
        
        self.line_style_combo = QComboBox()
        self.line_style_combo.addItems(["Solid", "Dash", "Dot", "Dash Dot"])
        self.line_style_combo.currentIndexChanged.connect(self.on_property_changed)
        style_layout.addRow("Line Style:", self.line_style_combo)
        
        style_group.setLayout(style_layout)
        layout.addWidget(style_group)
        
        # Text group
        text_group = QGroupBox("Text")
        text_layout = QFormLayout()
        
        self.font_btn = QPushButton("Choose Font")
        self.font_btn.clicked.connect(self.choose_font)
        text_layout.addRow("Font:", self.font_btn)
        
        self.text_color_btn = QPushButton("Choose Color")
        self.text_color_btn.clicked.connect(self.choose_text_color)
        text_layout.addRow("Text Color:", self.text_color_btn)
        
        text_group.setLayout(text_layout)
        layout.addWidget(text_group)
        
        # Table group
        table_group = QGroupBox("Table")
        table_layout = QFormLayout()
        
        self.rows_spin = QSpinBox()
        self.rows_spin.setRange(1, 100)
        self.rows_spin.valueChanged.connect(self.on_property_changed)
        table_layout.addRow("Rows:", self.rows_spin)
        
        self.columns_spin = QSpinBox()
        self.columns_spin.setRange(1, 100)
        self.columns_spin.valueChanged.connect(self.on_property_changed)
        table_layout.addRow("Columns:", self.columns_spin)
        
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        layout.addStretch()
        self.setWidget(widget)
        
        # Initially hide all groups
        pos_group.hide()
        style_group.hide()
        text_group.hide()
        table_group.hide()
        
        self.groups = {
            'position': pos_group,
            'style': style_group,
            'text': text_group,
            'table': table_group
        }
    
    def set_element(self, element: DesignElement, graphics_item: QGraphicsItem):
        """Set the element to edit"""
        self.current_element = element
        self.current_graphics = graphics_item
        
        # Hide all groups first
        for group in self.groups.values():
            group.hide()
        
        if element is None:
            return
        
        # Show relevant groups
        self.groups['position'].show()
        
        # Update position values
        self.x_spin.setValue(element.x)
        self.y_spin.setValue(element.y)
        self.width_spin.setValue(element.width)
        self.height_spin.setValue(element.height)
        self.rotation_spin.setValue(element.rotation)
        
        # Show type-specific groups
        if isinstance(element, RectangleElement):
            self.groups['style'].show()
            self.border_width_spin.setValue(element.border_width)
        
        if isinstance(element, (TextElement, HeaderElement)):
            self.groups['text'].show()
        
        if isinstance(element, TableElement):
            self.groups['style'].show()
            self.groups['table'].show()
            self.rows_spin.setValue(element.rows)
            self.columns_spin.setValue(element.columns)
    
    def on_property_changed(self):
        """Handle property changes"""
        if self.current_element is None:
            return
        
        # Update element properties
        self.current_element.x = self.x_spin.value()
        self.current_element.y = self.y_spin.value()
        self.current_element.width = self.width_spin.value()
        self.current_element.height = self.height_spin.value()
        self.current_element.rotation = self.rotation_spin.value()
        
        if isinstance(self.current_element, RectangleElement):
            self.current_element.border_width = self.border_width_spin.value()
            line_styles = [Qt.PenStyle.SolidLine, Qt.PenStyle.DashLine, 
                          Qt.PenStyle.DotLine, Qt.PenStyle.DashDotLine]
            self.current_element.border_style = line_styles[self.line_style_combo.currentIndex()]
        
        if isinstance(self.current_element, TableElement):
            self.current_element.rows = self.rows_spin.value()
            self.current_element.columns = self.columns_spin.value()
        
        # Update graphics item
        if hasattr(self.current_graphics, 'update_from_element'):
            self.current_graphics.update_from_element()
        if hasattr(self.current_graphics, 'update_appearance'):
            self.current_graphics.update_appearance()
    
    def choose_border_color(self):
        """Choose border color"""
        if not isinstance(self.current_element, RectangleElement):
            return
        
        color = QColorDialog.getColor(QColor(self.current_element.border_color))
        if color.isValid():
            self.current_element.border_color = color.name()
            self.settings.add_recent_color(color.name())
            if hasattr(self.current_graphics, 'update_appearance'):
                self.current_graphics.update_appearance()
    
    def choose_fill_color(self):
        """Choose fill color"""
        if not isinstance(self.current_element, RectangleElement):
            return
        
        color = QColorDialog.getColor(QColor(self.current_element.fill_color))
        if color.isValid():
            self.current_element.fill_color = color.name()
            self.settings.add_recent_color(color.name())
            if hasattr(self.current_graphics, 'update_appearance'):
                self.current_graphics.update_appearance()
    
    def choose_text_color(self):
        """Choose text color"""
        if not isinstance(self.current_element, (TextElement, HeaderElement)):
            return
        
        color = QColorDialog.getColor(QColor(self.current_element.text_color))
        if color.isValid():
            self.current_element.text_color = color.name()
            self.settings.add_recent_color(color.name())
            if hasattr(self.current_graphics, 'update_from_element'):
                self.current_graphics.update_from_element()
    
    def choose_font(self):
        """Choose font"""
        if not isinstance(self.current_element, (TextElement, HeaderElement)):
            return
        
        current_font = QFont(self.current_element.font_family, 
                            self.current_element.font_size)
        current_font.setBold(self.current_element.font_bold)
        current_font.setItalic(self.current_element.font_italic)
        
        font, ok = QFontDialog.getFont(current_font)
        if ok:
            self.current_element.font_family = font.family()
            self.current_element.font_size = font.pointSize()
            self.current_element.font_bold = font.bold()
            self.current_element.font_italic = font.italic()
            self.settings.add_recent_font(font.family())
            
            if hasattr(self.current_graphics, 'update_from_element'):
                self.current_graphics.update_from_element()


class PageSizeDialog(QDialog):
    """Dialog for setting page size"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Page Size")
        
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        
        self.size_combo = QComboBox()
        self.size_combo.addItems(PAGE_SIZES.keys())
        self.size_combo.currentTextChanged.connect(self.on_size_changed)
        form.addRow("Size:", self.size_combo)
        
        self.width_spin = QDoubleSpinBox()
        self.width_spin.setRange(1, 100)
        self.width_spin.setSuffix(" in")
        self.width_spin.setValue(8.5)
        form.addRow("Width:", self.width_spin)
        
        self.height_spin = QDoubleSpinBox()
        self.height_spin.setRange(1, 100)
        self.height_spin.setSuffix(" in")
        self.height_spin.setValue(11)
        form.addRow("Height:", self.height_spin)
        
        self.orientation_combo = QComboBox()
        self.orientation_combo.addItems([e.value for e in PageOrientation])
        form.addRow("Orientation:", self.orientation_combo)
        
        layout.addLayout(form)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def on_size_changed(self, size_name):
        """Handle size selection change"""
        if size_name in PAGE_SIZES:
            page_size = PAGE_SIZES[size_name]
            self.width_spin.setValue(page_size.width)
            self.height_spin.setValue(page_size.height)
            
            # Enable custom inputs only for Custom size
            is_custom = size_name == "Custom"
            self.width_spin.setEnabled(is_custom)
            self.height_spin.setEnabled(is_custom)
    
    def get_page_size(self) -> PageSize:
        """Get the selected page size"""
        return PageSize(
            self.size_combo.currentText(),
            self.width_spin.value(),
            self.height_spin.value()
        )
    
    def get_orientation(self) -> PageOrientation:
        """Get the selected orientation"""
        return PageOrientation(self.orientation_combo.currentText())


class GridSettingsDialog(QDialog):
    """Dialog for grid settings"""
    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("Grid Settings")
        
        layout = QVBoxLayout(self)
        
        self.enabled_check = QCheckBox("Enable Grid")
        self.enabled_check.setChecked(settings.grid_enabled)
        layout.addWidget(self.enabled_check)
        
        form = QFormLayout()
        
        self.unit_combo = QComboBox()
        self.unit_combo.addItems([e.value for e in GridUnit])
        self.unit_combo.setCurrentText(settings.grid_unit.value)
        form.addRow("Unit:", self.unit_combo)
        
        self.spacing_spin = QSpinBox()
        self.spacing_spin.setRange(1, 1000)
        self.spacing_spin.setValue(settings.grid_spacing)
        form.addRow("Spacing:", self.spacing_spin)
        
        layout.addLayout(form)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def apply_settings(self):
        """Apply settings"""
        self.settings.grid_enabled = self.enabled_check.isChecked()
        self.settings.grid_unit = GridUnit(self.unit_combo.currentText())
        self.settings.grid_spacing = self.spacing_spin.value()
        self.settings.save()


class MainWindow(QMainWindow):
    """Main application window"""
    def __init__(self):
        super().__init__()
        self.settings = Settings()
        self.setup_ui()
        self.current_file = None
        
        self.setWindowTitle("Stationery Designer")
        self.resize(1200, 800)
    
    def setup_ui(self):
        """Setup the user interface"""
        # Create canvas
        self.canvas = CanvasView(self.settings)
        self.setCentralWidget(self.canvas)
        
        # Create property panel
        self.property_panel = PropertyPanel(self.settings)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.property_panel)
        
        # Connect canvas selection to property panel
        self.canvas.scene.selectionChanged.connect(self.on_selection_changed)
        
        # Create toolbars
        self.create_menus()
        self.create_toolbars()
    
    def create_menus(self):
        """Create menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self.new_file)
        file_menu.addAction(new_action)
        
        open_action = QAction("&Open...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        save_as_action.triggered.connect(self.save_file_as)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        export_pdf_action = QAction("Export to &PDF...", self)
        export_pdf_action.triggered.connect(self.export_pdf)
        file_menu.addAction(export_pdf_action)
        
        print_action = QAction("&Print...", self)
        print_action.setShortcut(QKeySequence.StandardKey.Print)
        print_action.triggered.connect(self.print_document)
        file_menu.addAction(print_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        
        delete_action = QAction("&Delete", self)
        delete_action.setShortcut(QKeySequence.StandardKey.Delete)
        delete_action.triggered.connect(self.canvas.remove_selected)
        edit_menu.addAction(delete_action)
        
        edit_menu.addSeparator()
        
        page_size_action = QAction("&Page Size...", self)
        page_size_action.triggered.connect(self.show_page_size_dialog)
        edit_menu.addAction(page_size_action)
        
        grid_settings_action = QAction("&Grid Settings...", self)
        grid_settings_action.triggered.connect(self.show_grid_settings)
        edit_menu.addAction(grid_settings_action)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        toggle_grid_action = QAction("Toggle &Grid", self)
        toggle_grid_action.setCheckable(True)
        toggle_grid_action.setChecked(self.settings.grid_enabled)
        toggle_grid_action.triggered.connect(self.toggle_grid)
        view_menu.addAction(toggle_grid_action)
        
        zoom_in_action = QAction("Zoom &In", self)
        zoom_in_action.setShortcut(QKeySequence.StandardKey.ZoomIn)
        zoom_in_action.triggered.connect(lambda: self.canvas.scale(1.2, 1.2))
        view_menu.addAction(zoom_in_action)
        
        zoom_out_action = QAction("Zoom &Out", self)
        zoom_out_action.setShortcut(QKeySequence.StandardKey.ZoomOut)
        zoom_out_action.triggered.connect(lambda: self.canvas.scale(1/1.2, 1/1.2))
        view_menu.addAction(zoom_out_action)
        
        zoom_reset_action = QAction("&Reset Zoom", self)
        zoom_reset_action.triggered.connect(lambda: self.canvas.setTransform(QTransform()))
        view_menu.addAction(zoom_reset_action)
    
    def create_toolbars(self):
        """Create toolbars"""
        # Elements toolbar
        elements_toolbar = QToolBar("Elements")
        elements_toolbar.setObjectName("ElementsToolbar")
        self.addToolBar(elements_toolbar)
        
        add_rect_action = QAction("Rectangle", self)
        add_rect_action.triggered.connect(self.add_rectangle)
        elements_toolbar.addAction(add_rect_action)
        
        add_text_action = QAction("Text", self)
        add_text_action.triggered.connect(self.add_text)
        elements_toolbar.addAction(add_text_action)
        
        add_line_action = QAction("Line", self)
        add_line_action.triggered.connect(self.add_line)
        elements_toolbar.addAction(add_line_action)
        
        add_table_action = QAction("Table", self)
        add_table_action.triggered.connect(self.add_table)
        elements_toolbar.addAction(add_table_action)
        
        add_header_action = QAction("Header", self)
        add_header_action.triggered.connect(self.add_header)
        elements_toolbar.addAction(add_header_action)
        
        add_divider_action = QAction("Divider", self)
        add_divider_action.triggered.connect(self.add_divider)
        elements_toolbar.addAction(add_divider_action)
    
    def add_rectangle(self):
        """Add rectangle element"""
        element = RectangleElement()
        element.x = 50
        element.y = 50
        element.width = 200
        element.height = 150
        self.canvas.add_element(element)
    
    def add_text(self):
        """Add text element"""
        element = TextElement()
        element.x = 50
        element.y = 50
        element.text = "Enter text here"
        self.canvas.add_element(element)
    
    def add_line(self):
        """Add line element"""
        element = LineElement()
        element.x = 50
        element.y = 50
        element.x2 = 250
        element.y2 = 50
        self.canvas.add_element(element)
    
    def add_table(self):
        """Add table element"""
        element = TableElement()
        element.x = 50
        element.y = 50
        element.width = 400
        element.height = 300
        element.rows = 5
        element.columns = 4
        self.canvas.add_element(element)
    
    def add_header(self):
        """Add header element"""
        element = HeaderElement()
        element.x = 50
        element.y = 50
        element.text = "Header Text"
        self.canvas.add_element(element)
    
    def add_divider(self):
        """Add divider element"""
        element = DividerElement()
        element.x = 50
        element.y = 100
        element.x2 = 550
        element.y2 = 100
        self.canvas.add_element(element)
    
    def on_selection_changed(self):
        """Handle selection change in canvas"""
        result = self.canvas.get_selected_element()
        if result:
            element, graphics = result
            self.property_panel.set_element(element, graphics)
        else:
            self.property_panel.set_element(None, None)
    
    def show_page_size_dialog(self):
        """Show page size dialog"""
        dialog = PageSizeDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            page_size = dialog.get_page_size()
            orientation = dialog.get_orientation()
            self.canvas.set_page_size(page_size, orientation)
    
    def show_grid_settings(self):
        """Show grid settings dialog"""
        dialog = GridSettingsDialog(self.settings, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            dialog.apply_settings()
            self.canvas.viewport().update()
    
    def toggle_grid(self, checked):
        """Toggle grid visibility"""
        self.settings.grid_enabled = checked
        self.settings.save()
        self.canvas.viewport().update()
    
    def new_file(self):
        """Create new file"""
        reply = QMessageBox.question(
            self, "New File",
            "Are you sure you want to create a new file? Unsaved changes will be lost.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.canvas.clear_canvas()
            self.current_file = None
            self.setWindowTitle("Stationery Designer")
    
    def save_file(self):
        """Save current file"""
        if self.current_file:
            self.save_to_file(self.current_file)
        else:
            self.save_file_as()
    
    def save_file_as(self):
        """Save file as"""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save File", "", "Stationery Files (*.stationery);;All Files (*)"
        )
        
        if filename:
            self.save_to_file(filename)
            self.current_file = filename
            self.setWindowTitle(f"Stationery Designer - {os.path.basename(filename)}")
    
    def save_to_file(self, filename):
        """Save design to file"""
        try:
            data = {
                'version': '1.0',
                'page_width': self.canvas.page_width,
                'page_height': self.canvas.page_height,
                'orientation': self.canvas.orientation.value,
                'elements': []
            }
            
            for element, graphics in self.canvas.graphics_elements:
                # Update element from graphics before saving
                if hasattr(graphics, 'update_element'):
                    graphics.update_element()
                data['elements'].append(element.to_dict())
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            
            QMessageBox.information(self, "Success", "File saved successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error saving file: {str(e)}")
    
    def open_file(self):
        """Open file"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Open File", "", "Stationery Files (*.stationery);;All Files (*)"
        )
        
        if filename:
            self.load_from_file(filename)
            self.current_file = filename
            self.setWindowTitle(f"Stationery Designer - {os.path.basename(filename)}")
    
    def load_from_file(self, filename):
        """Load design from file"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            self.canvas.clear_canvas()
            
            # Set page size
            self.canvas.page_width = data.get('page_width', 816)
            self.canvas.page_height = data.get('page_height', 1056)
            self.canvas.orientation = PageOrientation(data.get('orientation', 'Portrait'))
            self.canvas.update_scene_rect()
            
            # Load elements
            for elem_data in data.get('elements', []):
                element = DesignElement.from_dict(elem_data)
                
                # Recreate proper element type with all properties
                if elem_data['type'] == 'Rectangle':
                    element = RectangleElement()
                    element.border_color = elem_data.get('border_color', '#000000')
                    element.fill_color = elem_data.get('fill_color', '#FFFFFF')
                    element.border_width = elem_data.get('border_width', 1)
                    element.border_style = Qt.PenStyle(elem_data.get('border_style', 1))
                elif elem_data['type'] == 'Text':
                    element = TextElement()
                    element.text = elem_data.get('text', 'Text')
                    element.font_family = elem_data.get('font_family', 'Arial')
                    element.font_size = elem_data.get('font_size', 12)
                    element.font_bold = elem_data.get('font_bold', False)
                    element.font_italic = elem_data.get('font_italic', False)
                    element.text_color = elem_data.get('text_color', '#000000')
                elif elem_data['type'] == 'Line':
                    element = LineElement()
                    element.x2 = elem_data.get('x2', 100)
                    element.y2 = elem_data.get('y2', 0)
                    element.line_color = elem_data.get('line_color', '#000000')
                    element.line_width = elem_data.get('line_width', 1)
                    element.line_style = Qt.PenStyle(elem_data.get('line_style', 1))
                elif elem_data['type'] == 'Table':
                    element = TableElement()
                    element.rows = elem_data.get('rows', 5)
                    element.columns = elem_data.get('columns', 3)
                    element.border_color = elem_data.get('border_color', '#000000')
                    element.border_width = elem_data.get('border_width', 1)
                    element.header_fill = elem_data.get('header_fill', '#CCCCCC')
                    element.cell_fill = elem_data.get('cell_fill', '#FFFFFF')
                elif elem_data['type'] == 'Header':
                    element = HeaderElement()
                    element.text = elem_data.get('text', 'Header')
                    element.font_family = elem_data.get('font_family', 'Arial')
                    element.font_size = elem_data.get('font_size', 24)
                    element.font_bold = elem_data.get('font_bold', True)
                    element.text_color = elem_data.get('text_color', '#000000')
                    element.underline = elem_data.get('underline', True)
                elif elem_data['type'] == 'Divider':
                    element = DividerElement()
                    element.x2 = elem_data.get('x2', 100)
                    element.y2 = elem_data.get('y2', 0)
                    element.line_color = elem_data.get('line_color', '#000000')
                    element.line_width = elem_data.get('line_width', 2)
                
                # Set common properties
                element.x = elem_data['x']
                element.y = elem_data['y']
                element.width = elem_data['width']
                element.height = elem_data['height']
                element.rotation = elem_data['rotation']
                
                self.canvas.add_element(element)
            
            QMessageBox.information(self, "Success", "File loaded successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error loading file: {str(e)}")
    
    def export_pdf(self):
        """Export to PDF"""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export to PDF", "", "PDF Files (*.pdf);;All Files (*)"
        )
        
        if filename:
            try:
                # Calculate page size in points (72 points = 1 inch)
                if self.canvas.orientation == PageOrientation.LANDSCAPE:
                    page_width = self.canvas.page_height / 96 * 72
                    page_height = self.canvas.page_width / 96 * 72
                else:
                    page_width = self.canvas.page_width / 96 * 72
                    page_height = self.canvas.page_height / 96 * 72
                
                c = canvas.Canvas(filename, pagesize=(page_width, page_height))
                
                # Draw elements
                for element, graphics in self.canvas.graphics_elements:
                    if hasattr(graphics, 'update_element'):
                        graphics.update_element()
                    
                    self.draw_element_pdf(c, element, page_height)
                
                c.save()
                QMessageBox.information(self, "Success", "PDF exported successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error exporting PDF: {str(e)}")
    
    def draw_element_pdf(self, c: canvas.Canvas, element: DesignElement, page_height: float):
        """Draw element on PDF canvas"""
        # Convert from pixels to points
        x = element.x / 96 * 72
        y = page_height - (element.y / 96 * 72)  # Flip Y coordinate
        width = element.width / 96 * 72
        height = element.height / 96 * 72
        
        if isinstance(element, RectangleElement):
            c.setStrokeColor(self.qcolor_to_reportlab(element.border_color))
            c.setFillColor(self.qcolor_to_reportlab(element.fill_color))
            c.setLineWidth(element.border_width)
            c.rect(x, y - height, width, height, stroke=1, fill=1)
        
        elif isinstance(element, (TextElement, HeaderElement)):
            c.setFillColor(self.qcolor_to_reportlab(element.text_color))
            c.setFont(element.font_family, element.font_size)
            c.drawString(x, y, element.text)
        
        elif isinstance(element, (LineElement, DividerElement)):
            x2 = element.x2 / 96 * 72
            y2 = page_height - (element.y2 / 96 * 72)
            c.setStrokeColor(self.qcolor_to_reportlab(element.line_color))
            c.setLineWidth(element.line_width)
            c.line(x, y, x2, y2)
        
        elif isinstance(element, TableElement):
            cell_width = width / element.columns
            cell_height = height / element.rows
            
            c.setStrokeColor(self.qcolor_to_reportlab(element.border_color))
            c.setLineWidth(element.border_width)
            
            # Draw cells
            for row in range(element.rows):
                for col in range(element.columns):
                    cell_x = x + col * cell_width
                    cell_y = y - height + row * cell_height
                    
                    if row == 0:
                        c.setFillColor(self.qcolor_to_reportlab(element.header_fill))
                    else:
                        c.setFillColor(self.qcolor_to_reportlab(element.cell_fill))
                    
                    c.rect(cell_x, cell_y, cell_width, cell_height, stroke=1, fill=1)
    
    def qcolor_to_reportlab(self, color_str: str):
        """Convert QColor string to ReportLab color"""
        qcolor = QColor(color_str)
        return rl_colors.Color(
            qcolor.red() / 255.0,
            qcolor.green() / 255.0,
            qcolor.blue() / 255.0
        )
    
    def print_document(self):
        """Print document"""
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        
        # Set page size
        if self.canvas.orientation == PageOrientation.LANDSCAPE:
            printer.setPageOrientation(QPageLayout.Orientation.Landscape)
        else:
            printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            painter = QPainter(printer)
            self.canvas.scene.render(painter)
            painter.end()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Stationery Designer")
    app.setOrganizationName("StationeryDesigner")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
