"""
Data models for design elements
"""

from dataclasses import dataclass
from enum import Enum
from PyQt6.QtCore import Qt


class GridUnit(Enum):
    """Grid unit types"""
    PIXELS = "Pixels"
    INCHES_16TH = "1/16 Inches"
    MILLIMETERS = "Millimeters"


class ElementType(Enum):
    """Design element types"""
    RECTANGLE = "Rectangle"
    TEXT = "Text"
    LINE = "Line"
    TABLE = "Table"
    HEADER = "Header"
    DIVIDER = "Divider"


class PageOrientation(Enum):
    """Page orientation"""
    PORTRAIT = "Portrait"
    LANDSCAPE = "Landscape"


@dataclass
class PageSize:
    """Page size definition"""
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
            elem.border_color = data.get('border_color', '#000000')
            elem.fill_color = data.get('fill_color', '#FFFFFF')
            elem.border_width = data.get('border_width', 1)
            elem.border_style = Qt.PenStyle(data.get('border_style', 1))
        elif element_type == ElementType.TEXT:
            elem = TextElement()
            elem.text = data.get('text', 'Text')
            elem.font_family = data.get('font_family', 'Arial')
            elem.font_size = data.get('font_size', 12)
            elem.font_bold = data.get('font_bold', False)
            elem.font_italic = data.get('font_italic', False)
            elem.text_color = data.get('text_color', '#000000')
        elif element_type == ElementType.LINE:
            elem = LineElement()
            elem.x2 = data.get('x2', 100)
            elem.y2 = data.get('y2', 0)
            elem.line_color = data.get('line_color', '#000000')
            elem.line_width = data.get('line_width', 1)
            elem.line_style = Qt.PenStyle(data.get('line_style', 1))
        elif element_type == ElementType.TABLE:
            elem = TableElement()
            elem.rows = data.get('rows', 5)
            elem.columns = data.get('columns', 3)
            elem.border_color = data.get('border_color', '#000000')
            elem.border_width = data.get('border_width', 1)
            elem.header_fill = data.get('header_fill', '#CCCCCC')
            elem.cell_fill = data.get('cell_fill', '#FFFFFF')
        elif element_type == ElementType.HEADER:
            elem = HeaderElement()
            elem.text = data.get('text', 'Header')
            elem.font_family = data.get('font_family', 'Arial')
            elem.font_size = data.get('font_size', 24)
            elem.font_bold = data.get('font_bold', True)
            elem.text_color = data.get('text_color', '#000000')
            elem.underline = data.get('underline', True)
        elif element_type == ElementType.DIVIDER:
            elem = DividerElement()
            elem.x2 = data.get('x2', 100)
            elem.y2 = data.get('y2', 0)
            elem.line_color = data.get('line_color', '#000000')
            elem.line_width = data.get('line_width', 2)
        else:
            elem = DesignElement(element_type)
        
        # Set common properties
        elem.x = data['x']
        elem.y = data['y']
        elem.width = data['width']
        elem.height = data['height']
        elem.rotation = data['rotation']
        
        return elem


class RectangleElement(DesignElement):
    """Rectangle element"""
    
    def __init__(self):
        super().__init__(ElementType.RECTANGLE)
        self.border_color = "#000000"
        self.fill_color = "#FFFFFF"
        self.border_width = 1
        self.border_style = Qt.PenStyle.SolidLine
        # Better default size
        self.width = 200
        self.height = 150
    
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
    """Text element"""
    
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
    """Line element"""
    
    def __init__(self):
        super().__init__(ElementType.LINE)
        # Better default end position
        self.x2 = 200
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
    """Table element"""
    
    def __init__(self):
        super().__init__(ElementType.TABLE)
        self.rows = 5
        self.columns = 3
        self.border_color = "#000000"
        self.border_width = 1
        self.header_fill = "#CCCCCC"
        self.cell_fill = "#FFFFFF"
        # Better default size
        self.width = 400
        self.height = 300
    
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
    """Header element (formatted text)"""
    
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
    """Divider element (formatted line)"""
    
    def __init__(self):
        super().__init__()
        self.element_type = ElementType.DIVIDER
        self.line_width = 2