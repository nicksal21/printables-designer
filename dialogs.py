"""
Dialog windows
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QComboBox, QDoubleSpinBox,
    QSpinBox, QCheckBox, QDialogButtonBox, QDockWidget, QWidget,
    QGroupBox, QPushButton, QColorDialog, QFontDialog
)
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QColor, QFont

from models import (
    PageSize, PageOrientation, PAGE_SIZES, GridUnit,
    RectangleElement, DividerElement, LineElement, TextElement, HeaderElement, TableElement
)
from settings import Settings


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


class PropertyPanel(QDockWidget):
    """Panel for editing element properties"""
    
    def __init__(self, settings: Settings, parent=None):
        super().__init__("Properties", parent)
        self.settings = settings
        self.current_element = None
        self.current_graphics = None
        
        # Set minimum width to prevent jarring movements
        self.setMinimumWidth(300)
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Position and size group
        pos_group = QGroupBox("Position && Size")
        pos_layout = QFormLayout()
        
        self.x_spin = QDoubleSpinBox()
        self.x_spin.setRange(0, 10000)
        self.x_spin.setDecimals(1)
        self.x_spin.setSingleStep(1)
        self.x_spin.setSuffix(" px")
        self.x_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("X:", self.x_spin)
        
        self.y_spin = QDoubleSpinBox()
        self.y_spin.setRange(0, 10000)
        self.y_spin.setDecimals(1)
        self.y_spin.setSingleStep(1)
        self.y_spin.setSuffix(" px")
        self.y_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Y:", self.y_spin)
        
        self.width_spin = QDoubleSpinBox()
        self.width_spin.setRange(10, 10000)
        self.width_spin.setDecimals(1)
        self.width_spin.setSingleStep(10)
        self.width_spin.setSuffix(" px")
        self.width_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Width:", self.width_spin)
        
        self.height_spin = QDoubleSpinBox()
        self.height_spin.setRange(10, 10000)
        self.height_spin.setDecimals(1)
        self.height_spin.setSingleStep(10)
        self.height_spin.setSuffix(" px")
        self.height_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Height:", self.height_spin)
        
        self.rotation_spin = QDoubleSpinBox()
        self.rotation_spin.setRange(-360, 360)
        self.rotation_spin.setSuffix("°")
        self.rotation_spin.valueChanged.connect(self.on_property_changed)
        pos_layout.addRow("Rotation:", self.rotation_spin)
        
        self.reset_rotation_btn = QPushButton("Reset Rotation Center")
        self.reset_rotation_btn.clicked.connect(self.on_reset_rotation_center)
        pos_layout.addRow("", self.reset_rotation_btn)
        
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
        
        # Line/Divider group
        line_group = QGroupBox("Line")
        line_layout = QFormLayout()
        
        self.line_color_btn = QPushButton("Choose Color")
        self.line_color_btn.clicked.connect(self.choose_line_color)
        line_layout.addRow("Line Color:", self.line_color_btn)
        
        self.line_width_spin = QSpinBox()
        self.line_width_spin.setRange(1, 50)
        self.line_width_spin.valueChanged.connect(self.on_property_changed)
        line_layout.addRow("Line Width:", self.line_width_spin)
        
        self.line_style_combo2 = QComboBox()
        self.line_style_combo2.addItems(["Solid", "Dash", "Dot", "Dash Dot"])
        self.line_style_combo2.currentIndexChanged.connect(self.on_property_changed)
        line_layout.addRow("Line Style:", self.line_style_combo2)
        
        line_group.setLayout(line_layout)
        layout.addWidget(line_group)
        
        # Text group
        text_group = QGroupBox("Text")
        text_layout = QFormLayout()
        
        # Add text content field
        from PyQt6.QtWidgets import QLineEdit
        self.text_edit = QLineEdit()
        self.text_edit.textChanged.connect(self.on_text_changed)
        text_layout.addRow("Text:", self.text_edit)
        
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
        
        self.header_fill_btn = QPushButton("Choose Color")
        self.header_fill_btn.clicked.connect(self.choose_header_fill)
        table_layout.addRow("Header Fill:", self.header_fill_btn)
        
        self.cell_fill_btn = QPushButton("Choose Color")
        self.cell_fill_btn.clicked.connect(self.choose_cell_fill)
        table_layout.addRow("Cell Fill:", self.cell_fill_btn)
        
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        # Table cell group (add this after the table group)
        cell_group = QGroupBox("Table Cell")
        cell_layout = QFormLayout()
        
        self.cell_text_edit = QLineEdit()
        self.cell_text_edit.textChanged.connect(self.on_cell_property_changed)
        cell_layout.addRow("Cell Text:", self.cell_text_edit)
        
        self.cell_font_btn = QPushButton("Choose Font")
        self.cell_font_btn.clicked.connect(self.choose_cell_font)
        cell_layout.addRow("Cell Font:", self.cell_font_btn)
        
        self.cell_text_color_btn = QPushButton("Choose Color")
        self.cell_text_color_btn.clicked.connect(self.choose_cell_text_color)
        cell_layout.addRow("Text Color:", self.cell_text_color_btn)
        
        self.cell_bg_color_btn = QPushButton("Choose Color")
        self.cell_bg_color_btn.clicked.connect(self.choose_cell_bg_color)
        cell_layout.addRow("Background:", self.cell_bg_color_btn)
        
        cell_group.setLayout(cell_layout)
        layout.addWidget(cell_group)
        
        layout.addStretch()
        self.setWidget(widget)
        
        # Store group references
        self.groups = {
            'position': pos_group,
            'style': style_group,
            'line': line_group,
            'text': text_group,
            'table': table_group,
            'cell': cell_group
        }
        
        # Store current cell reference
        self.current_cell = None
        self.current_table = None
        
        # Keep all groups visible but empty
        self.clear_all()
        
    def on_reset_rotation_center(self):
        """Handle reset rotation center button click"""
        if self.current_graphics:
            self.current_graphics.rotation_center_offset = QPointF(0, 0)
            if hasattr(self.current_graphics, 'update_handle_positions'):
                self.current_graphics.update_handle_positions()
            if hasattr(self.current_graphics, 'update'):
                self.current_graphics.update()
    
    def clear_all(self):
        """Clear all property fields"""
        for group in self.groups.values():
            group.setEnabled(False)
    
    def update_from_element(self):
        """Update all fields from current element"""
        if not self.current_element:
            return
        
        # Block signals during update
        self.x_spin.blockSignals(True)
        self.y_spin.blockSignals(True)
        self.width_spin.blockSignals(True)
        self.height_spin.blockSignals(True)
        self.rotation_spin.blockSignals(True)
        
        # Update position values
        self.x_spin.setValue(self.current_element.x)
        self.y_spin.setValue(self.current_element.y)
        self.width_spin.setValue(self.current_element.width)
        self.height_spin.setValue(self.current_element.height)
        self.rotation_spin.setValue(self.current_element.rotation)
        
        # Unblock signals
        self.x_spin.blockSignals(False)
        self.y_spin.blockSignals(False)
        self.width_spin.blockSignals(False)
        self.height_spin.blockSignals(False)
        self.rotation_spin.blockSignals(False)
        
        # Update text fields
        if isinstance(self.current_element, (TextElement, HeaderElement)):
            self.text_edit.blockSignals(True)
            self.text_edit.setText(self.current_element.text)
            self.text_edit.blockSignals(False)
        
        # Update line fields
        if isinstance(self.current_element, (LineElement, DividerElement)):
            self.line_width_spin.blockSignals(True)
            self.line_width_spin.setValue(self.current_element.line_width)
            self.line_width_spin.blockSignals(False)
            
            self.line_style_combo2.blockSignals(True)
            style_index = {
                Qt.PenStyle.SolidLine: 0,
                Qt.PenStyle.DashLine: 1,
                Qt.PenStyle.DotLine: 2,
                Qt.PenStyle.DashDotLine: 3
            }.get(self.current_element.line_style, 0)
            self.line_style_combo2.setCurrentIndex(style_index)
            self.line_style_combo2.blockSignals(False)
    
    def on_text_changed(self, text):
        """Handle text content changes"""
        if self.current_element and isinstance(self.current_element, (TextElement, HeaderElement)):
            self.current_element.text = text
            if hasattr(self.current_graphics, 'update_from_element'):
                self.current_graphics.update_from_element()
    
    def set_cell(self, table, cell):
        """Set the currently selected cell for editing"""
        self.current_table = table
        self.current_cell = cell
        
        # Enable cell group
        self.groups['cell'].setEnabled(True)
        
        # Update cell properties display
        self.cell_text_edit.blockSignals(True)
        self.cell_text_edit.setText(cell.properties.get('text', ''))
        self.cell_text_edit.blockSignals(False)
    
    def on_cell_property_changed(self):
        """Handle cell property changes"""
        if not self.current_cell:
            return
        
        # Update cell text
        text = self.cell_text_edit.text()
        self.current_cell.update_property('text', text)
    
    def choose_cell_font(self):
        """Choose font for selected cell"""
        if not self.current_cell:
            return
        
        props = self.current_cell.properties
        current_font = QFont(props.get('font_family', 'Arial'), 
                            props.get('font_size', 9))
        current_font.setBold(props.get('font_bold', False))
        current_font.setItalic(props.get('font_italic', False))
        
        font, ok = QFontDialog.getFont(current_font)
        if ok:
            self.current_cell.update_property('font_family', font.family())
            self.current_cell.update_property('font_size', font.pointSize())
            self.current_cell.update_property('font_bold', font.bold())
            self.current_cell.update_property('font_italic', font.italic())
            self.settings.add_recent_font(font.family())
    
    def choose_cell_text_color(self):
        """Choose text color for selected cell"""
        if not self.current_cell:
            return
        
        current_color = self.current_cell.properties.get('text_color', '#000000')
        color = QColorDialog.getColor(QColor(current_color))
        if color.isValid():
            self.current_cell.update_property('text_color', color.name())
            self.settings.add_recent_color(color.name())
    
    def choose_cell_bg_color(self):
        """Choose background color for selected cell"""
        if not self.current_cell:
            return
        
        current_color = self.current_cell.properties.get('background_color', '#FFFFFF')
        color = QColorDialog.getColor(QColor(current_color))
        if color.isValid():
            self.current_cell.update_property('background_color', color.name())
            self.settings.add_recent_color(color.name())
    
    def set_element(self, element, graphics_item):
        """Set the element to edit"""
        self.current_element = element
        self.current_graphics = graphics_item
        self.current_cell = None  # Clear cell selection
        self.current_table = None
        
        # Clear and disable all groups first
        self.clear_all()
        
        if element is None:
            return
        
        # Enable relevant groups
        self.groups['position'].setEnabled(True)
        
        # Update position values
        self.update_from_element()
        
        # Enable and update type-specific groups
        if isinstance(element, RectangleElement):
            self.groups['style'].setEnabled(True)
            self.border_width_spin.blockSignals(True)
            self.border_width_spin.setValue(element.border_width)
            self.border_width_spin.blockSignals(False)
            
            self.line_style_combo.blockSignals(True)
            style_index = {
                Qt.PenStyle.SolidLine: 0,
                Qt.PenStyle.DashLine: 1,
                Qt.PenStyle.DotLine: 2,
                Qt.PenStyle.DashDotLine: 3
            }.get(element.border_style, 0)
            self.line_style_combo.setCurrentIndex(style_index)
            self.line_style_combo.blockSignals(False)
        
        if isinstance(element, (TextElement, HeaderElement)):
            self.groups['text'].setEnabled(True)
            self.text_edit.blockSignals(True)
            self.text_edit.setText(element.text)
            self.text_edit.blockSignals(False)
        
        if isinstance(element, (LineElement, DividerElement)):
            self.groups['line'].setEnabled(True)
            self.line_width_spin.blockSignals(True)
            self.line_width_spin.setValue(element.line_width)
            self.line_width_spin.blockSignals(False)
            
            self.line_style_combo2.blockSignals(True)
            style_index = {
                Qt.PenStyle.SolidLine: 0,
                Qt.PenStyle.DashLine: 1,
                Qt.PenStyle.DotLine: 2,
                Qt.PenStyle.DashDotLine: 3
            }.get(element.line_style, 0)
            self.line_style_combo2.setCurrentIndex(style_index)
            self.line_style_combo2.blockSignals(False)
        
        if isinstance(element, TableElement):
            self.groups['style'].setEnabled(True)
            self.groups['table'].setEnabled(True)
            
            self.rows_spin.blockSignals(True)
            self.columns_spin.blockSignals(True)
            self.rows_spin.setValue(element.rows)
            self.columns_spin.setValue(element.columns)
            self.rows_spin.blockSignals(False)
            self.columns_spin.blockSignals(False)
            
            self.border_width_spin.blockSignals(True)
            self.border_width_spin.setValue(element.border_width)
            self.border_width_spin.blockSignals(False)
            
            self.line_style_combo.blockSignals(True)
            style_index = {
                Qt.PenStyle.SolidLine: 0,
                Qt.PenStyle.DashLine: 1,
                Qt.PenStyle.DotLine: 2,
                Qt.PenStyle.DashDotLine: 3
            }.get(Qt.PenStyle.SolidLine, 0)
            self.line_style_combo.setCurrentIndex(style_index)
            self.line_style_combo.blockSignals(False)
    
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
        
        if isinstance(self.current_element, (LineElement, DividerElement)):
            self.current_element.line_width = self.line_width_spin.value()
            line_styles = [Qt.PenStyle.SolidLine, Qt.PenStyle.DashLine, 
                        Qt.PenStyle.DotLine, Qt.PenStyle.DashDotLine]
            self.current_element.line_style = line_styles[self.line_style_combo2.currentIndex()]
        
        if isinstance(self.current_element, TableElement):
            # Check if rows or columns changed
            old_rows = self.current_element.rows
            old_cols = self.current_element.columns
            new_rows = self.rows_spin.value()
            new_cols = self.columns_spin.value()
            
            self.current_element.rows = new_rows
            self.current_element.columns = new_cols
            self.current_element.border_width = self.border_width_spin.value()
            
            # If dimensions changed, redraw the table
            if old_rows != new_rows or old_cols != new_cols:
                if hasattr(self.current_graphics, 'redraw_table'):
                    self.current_graphics.redraw_table()
        
        # Update graphics item
        if hasattr(self.current_graphics, 'update_from_element'):
            self.current_graphics.update_from_element()
        if hasattr(self.current_graphics, 'update_appearance'):
            self.current_graphics.update_appearance()
    
    def choose_border_color(self):
        """Choose border color"""
        if not isinstance(self.current_element, (RectangleElement, TableElement)):
            return
        
        current_color = self.current_element.border_color if isinstance(self.current_element, RectangleElement) else self.current_element.border_color
        color = QColorDialog.getColor(QColor(current_color))
        if color.isValid():
            self.current_element.border_color = color.name()
            self.settings.add_recent_color(color.name())
            if hasattr(self.current_graphics, 'update_appearance'):
                self.current_graphics.update_appearance()
            if hasattr(self.current_graphics, 'update_from_element'):
                self.current_graphics.update_from_element()
    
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
    
    def choose_line_color(self):
        """Choose line color"""
        if not isinstance(self.current_element, (LineElement, DividerElement)):
            return
        
        color = QColorDialog.getColor(QColor(self.current_element.line_color))
        if color.isValid():
            self.current_element.line_color = color.name()
            self.settings.add_recent_color(color.name())
            if hasattr(self.current_graphics, 'update_from_element'):
                self.current_graphics.update_from_element()
    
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
    
    def choose_header_fill(self):
        """Choose table header fill color"""
        if not isinstance(self.current_element, TableElement):
            return
        
        color = QColorDialog.getColor(QColor(self.current_element.header_fill))
        if color.isValid():
            self.current_element.header_fill = color.name()
            self.settings.add_recent_color(color.name())
            if hasattr(self.current_graphics, 'update_from_element'):
                self.current_graphics.update_from_element()
    
    def choose_cell_fill(self):
        """Choose table cell fill color"""
        if not isinstance(self.current_element, TableElement):
            return
        
        color = QColorDialog.getColor(QColor(self.current_element.cell_fill))
        if color.isValid():
            self.current_element.cell_fill = color.name()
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