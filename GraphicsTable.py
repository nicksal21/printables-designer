"""
Canvas view and graphics items
"""

from PyQt6.QtWidgets import (
    QGraphicsRectItem, 
    QGraphicsTextItem, QGraphicsItem,
    QGraphicsEllipseItem, QGraphicsLineItem,
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDialogButtonBox,
    QTextEdit, QPushButton, QColorDialog, QFontDialog, QComboBox,
    QToolBar, QFontComboBox, QSpinBox
)
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPen, QBrush, QColor, QFont, QCursor, QTextCursor, 
    QTextCharFormat, QAction, QIcon, QTextBlockFormat, QTextDocument
)

from models import (
    TableElement
)

class CellEditDialog(QDialog):
    """Dialog for editing cell properties with rich text"""
    
    def __init__(self, cell, parent=None):
        super().__init__(parent)
        self.cell = cell
        self.setWindowTitle("Edit Cell")
        self.resize(600, 400)
        
        layout = QVBoxLayout(self)
        
        # Create toolbar for text formatting
        toolbar = QToolBar()
        
        # Font selection
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(QFont(cell.properties.get('font_family', 'Arial')))
        self.font_combo.currentFontChanged.connect(self.on_font_changed)
        toolbar.addWidget(self.font_combo)
        
        # Font size
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(6, 72)
        self.font_size_spin.setValue(cell.properties.get('font_size', 9))
        self.font_size_spin.valueChanged.connect(self.on_font_size_changed)
        toolbar.addWidget(self.font_size_spin)
        
        toolbar.addSeparator()
        
        # Bold
        self.bold_action = QAction("B", self)
        self.bold_action.setCheckable(True)
        self.bold_action.setChecked(cell.properties.get('font_bold', False))
        self.bold_action.triggered.connect(self.on_bold)
        font = self.bold_action.font()
        font.setBold(True)
        self.bold_action.setFont(font)
        toolbar.addAction(self.bold_action)
        
        # Italic
        self.italic_action = QAction("I", self)
        self.italic_action.setCheckable(True)
        self.italic_action.setChecked(cell.properties.get('font_italic', False))
        self.italic_action.triggered.connect(self.on_italic)
        font = self.italic_action.font()
        font.setItalic(True)
        self.italic_action.setFont(font)
        toolbar.addAction(self.italic_action)
        
        # Underline
        self.underline_action = QAction("U", self)
        self.underline_action.setCheckable(True)
        self.underline_action.triggered.connect(self.on_underline)
        font = self.underline_action.font()
        font.setUnderline(True)
        self.underline_action.setFont(font)
        toolbar.addAction(self.underline_action)
        
        toolbar.addSeparator()
        
        # Text color
        self.text_color_btn = QPushButton("Text Color")
        self.text_color_btn.clicked.connect(self.choose_text_color)
        toolbar.addWidget(self.text_color_btn)
        
        # Background color
        self.bg_color_btn = QPushButton("Cell Background")
        self.bg_color_btn.clicked.connect(self.choose_bg_color)
        self.bg_color = QColor(cell.properties.get('background_color', '#FFFFFF'))
        self.update_bg_color_button()
        toolbar.addWidget(self.bg_color_btn)
        
        layout.addWidget(toolbar)
        
        # Alignment toolbar
        align_toolbar = QToolBar()
        
        # Horizontal alignment
        self.h_align_combo = QComboBox()
        self.h_align_combo.addItems(["Left", "Center", "Right", "Justify"])
        h_align = cell.properties.get('h_alignment', 'Left')
        self.h_align_combo.setCurrentText(h_align)
        self.h_align_combo.currentTextChanged.connect(self.on_h_align_changed)
        align_toolbar.addWidget(self.h_align_combo)
        
        # Vertical alignment
        self.v_align_combo = QComboBox()
        self.v_align_combo.addItems(["Top", "Middle", "Bottom"])
        v_align = cell.properties.get('v_alignment', 'Top')
        self.v_align_combo.setCurrentText(v_align)
        self.v_align_combo.currentTextChanged.connect(self.on_v_align_changed)
        align_toolbar.addWidget(self.v_align_combo)
        
        layout.addWidget(align_toolbar)
        
        # Rich text editor
        self.text_edit = QTextEdit()
        
        # Set initial HTML content or plain text
        if 'html' in cell.properties and cell.properties['html']:
            self.text_edit.setHtml(cell.properties['html'])
        else:
            self.text_edit.setPlainText(cell.properties.get('text', ''))
        
        # Connect for real-time updates
        self.text_edit.textChanged.connect(self.update_cell_preview)
        
        layout.addWidget(self.text_edit)
        
        # Dialog buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        # Update text edit cursor to match initial formatting
        cursor = self.text_edit.textCursor()
        cursor.select(QTextCursor.SelectionType.Document)
        self.text_edit.setTextCursor(cursor)
    
    def on_font_changed(self, font):
        """Change font for selected text"""
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            char_format = QTextCharFormat()
            char_format.setFontFamily(font.family())
            cursor.mergeCharFormat(char_format)
        else:
            # Apply to all text if nothing selected
            self.text_edit.selectAll()
            char_format = QTextCharFormat()
            char_format.setFontFamily(font.family())
            self.text_edit.textCursor().mergeCharFormat(char_format)
        self.update_cell_preview()
    
    def on_font_size_changed(self, size):
        """Change font size for selected text"""
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            char_format = QTextCharFormat()
            char_format.setFontPointSize(size)
            cursor.mergeCharFormat(char_format)
        else:
            # Apply to all text if nothing selected
            self.text_edit.selectAll()
            char_format = QTextCharFormat()
            char_format.setFontPointSize(size)
            self.text_edit.textCursor().mergeCharFormat(char_format)
        self.update_cell_preview()
    
    def on_bold(self):
        """Toggle bold for selected text"""
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            char_format = QTextCharFormat()
            char_format.setFontWeight(QFont.Weight.Bold if self.bold_action.isChecked() else QFont.Weight.Normal)
            cursor.mergeCharFormat(char_format)
        else:
            # Apply to all text if nothing selected
            self.text_edit.selectAll()
            char_format = QTextCharFormat()
            char_format.setFontWeight(QFont.Weight.Bold if self.bold_action.isChecked() else QFont.Weight.Normal)
            self.text_edit.textCursor().mergeCharFormat(char_format)
        self.update_cell_preview()
    
    def on_italic(self):
        """Toggle italic for selected text"""
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            char_format = QTextCharFormat()
            char_format.setFontItalic(self.italic_action.isChecked())
            cursor.mergeCharFormat(char_format)
        else:
            # Apply to all text if nothing selected
            self.text_edit.selectAll()
            char_format = QTextCharFormat()
            char_format.setFontItalic(self.italic_action.isChecked())
            self.text_edit.textCursor().mergeCharFormat(char_format)
        self.update_cell_preview()
    
    def on_underline(self):
        """Toggle underline for selected text"""
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            char_format = QTextCharFormat()
            char_format.setFontUnderline(self.underline_action.isChecked())
            cursor.mergeCharFormat(char_format)
        else:
            # Apply to all text if nothing selected
            self.text_edit.selectAll()
            char_format = QTextCharFormat()
            char_format.setFontUnderline(self.underline_action.isChecked())
            self.text_edit.textCursor().mergeCharFormat(char_format)
        self.update_cell_preview()
    
    def choose_text_color(self):
        """Choose text color for selected text"""
        color = QColorDialog.getColor(QColor("#000000"), self)
        if color.isValid():
            cursor = self.text_edit.textCursor()
            if cursor.hasSelection():
                char_format = QTextCharFormat()
                char_format.setForeground(color)
                cursor.mergeCharFormat(char_format)
            else:
                # Apply to all text if nothing selected
                self.text_edit.selectAll()
                char_format = QTextCharFormat()
                char_format.setForeground(color)
                self.text_edit.textCursor().mergeCharFormat(char_format)
            self.update_cell_preview()
    
    def choose_bg_color(self):
        """Choose background color for cell"""
        color = QColorDialog.getColor(self.bg_color, self)
        if color.isValid():
            self.bg_color = color
            self.update_bg_color_button()
            self.update_cell_preview()
    
    def update_bg_color_button(self):
        """Update background color button appearance"""
        self.bg_color_btn.setStyleSheet(
            f"background-color: {self.bg_color.name()}; "
            f"color: {'white' if self.bg_color.lightness() < 128 else 'black'};"
        )
    
    def on_h_align_changed(self, alignment):
        """Change horizontal alignment"""
        cursor = self.text_edit.textCursor()
        block_format = QTextBlockFormat()
        
        if alignment == "Left":
            block_format.setAlignment(Qt.AlignmentFlag.AlignLeft)
        elif alignment == "Center":
            block_format.setAlignment(Qt.AlignmentFlag.AlignCenter)
        elif alignment == "Right":
            block_format.setAlignment(Qt.AlignmentFlag.AlignRight)
        elif alignment == "Justify":
            block_format.setAlignment(Qt.AlignmentFlag.AlignJustify)
        
        cursor.mergeBlockFormat(block_format)
        self.update_cell_preview()
    
    def on_v_align_changed(self, alignment):
        """Change vertical alignment"""
        self.update_cell_preview()
    
    def update_cell_preview(self):
        """Update cell in real-time"""
        if hasattr(self.cell, 'update_from_dialog'):
            properties = {
                'html': self.text_edit.toHtml(),
                'text': self.text_edit.toPlainText(),
                'background_color': self.bg_color.name(),
                'h_alignment': self.h_align_combo.currentText(),
                'v_alignment': self.v_align_combo.currentText()
            }
            self.cell.update_from_dialog(properties)
    
    def get_properties(self):
        """Get the updated properties"""
        return {
            'html': self.text_edit.toHtml(),
            'text': self.text_edit.toPlainText(),
            'font_family': self.font_combo.currentFont().family(),
            'font_size': self.font_size_spin.value(),
            'font_bold': self.bold_action.isChecked(),
            'font_italic': self.italic_action.isChecked(),
            'text_color': '#000000',  # This will be in the HTML
            'background_color': self.bg_color.name(),
            'h_alignment': self.h_align_combo.currentText(),
            'v_alignment': self.v_align_combo.currentText()
        }


class GraphicsTable(QGraphicsRectItem):
    """Graphics item for tables with resize handles"""
    
    def __init__(self, element: TableElement, parent=None):
        super().__init__(parent)
        self.element = element
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.cell_items = []
        
        # Initialize column widths and row heights if not present
        if not hasattr(element, 'column_widths'):
            element.column_widths = [element.width / element.columns] * element.columns
        if not hasattr(element, 'row_heights'):
            element.row_heights = [element.height / element.rows] * element.rows
        if not hasattr(element, 'cell_properties'):
            element.cell_properties = {}
        
        # Resize handles for table
        self.handles = []
        self.handle_size = 8
        self.resizing = False
        self.resize_handle = None
        
        # Column/row resize handles
        self.col_dividers = []
        self.row_dividers = []
        self.resizing_col = None
        self.resizing_row = None
        
        self.selected_cell = None
        
        self.update_from_element()
        self.create_handles()
    
    def create_handles(self):
        """Create resize handles"""
        # Clear existing handles
        for handle in self.handles:
            if handle.scene():
                handle.scene().removeItem(handle)
        self.handles.clear()
        
        # Clear column/row dividers
        for divider in self.col_dividers + self.row_dividers:
            if divider.scene():
                divider.scene().removeItem(divider)
        self.col_dividers.clear()
        self.row_dividers.clear()
        
        # Create 8 resize handles (corners and midpoints) for the entire table
        for i in range(8):
            handle = QGraphicsEllipseItem(-self.handle_size/2, -self.handle_size/2, 
                                         self.handle_size, self.handle_size, self)
            handle.setBrush(QBrush(QColor("#4A90E2")))
            handle.setPen(QPen(QColor("#FFFFFF"), 1))
            handle.setZValue(1000)
            handle.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
            self.handles.append(handle)
        
        # Create column dividers (for resizing columns)
        x_pos = 0
        for i in range(self.element.columns - 1):
            x_pos += self.element.column_widths[i]
            divider = QGraphicsLineItem(x_pos, 0, x_pos, self.rect().height(), self)
            divider.setPen(QPen(Qt.PenStyle.NoPen))  # Invisible but interactive
            divider.setCursor(QCursor(Qt.CursorShape.SplitHCursor))
            divider.setZValue(500)
            self.col_dividers.append(divider)
        
        # Create row dividers (for resizing rows)
        y_pos = 0
        for i in range(self.element.rows - 1):
            y_pos += self.element.row_heights[i]
            divider = QGraphicsLineItem(0, y_pos, self.rect().width(), y_pos, self)
            divider.setPen(QPen(Qt.PenStyle.NoPen))  # Invisible but interactive
            divider.setCursor(QCursor(Qt.CursorShape.SplitVCursor))
            divider.setZValue(500)
            self.row_dividers.append(divider)
        
        self.update_handle_positions()
    
    def update_handle_positions(self):
        """Update positions of resize handles"""
        if not self.handles:
            return
        
        rect = self.rect()
        positions = [
            (rect.left(), rect.top()),
            (rect.center().x(), rect.top()),
            (rect.right(), rect.top()),
            (rect.right(), rect.center().y()),
            (rect.right(), rect.bottom()),
            (rect.center().x(), rect.bottom()),
            (rect.left(), rect.bottom()),
            (rect.left(), rect.center().y())
        ]
        
        for handle, pos in zip(self.handles, positions):
            handle.setPos(pos[0], pos[1])
    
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
        
        # Check for column divider drag
        x_pos = 0
        for i in range(len(self.col_dividers)):
            x_pos += self.element.column_widths[i]
            if abs(click_pos.x() - x_pos) < 5:
                self.resizing_col = i
                self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
                event.accept()
                return
        
        # Check for row divider drag
        y_pos = 0
        for i in range(len(self.row_dividers)):
            y_pos += self.element.row_heights[i]
            if abs(click_pos.y() - y_pos) < 5:
                self.resizing_row = i
                self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
                event.accept()
                return
        
        # Check resize handles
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
                    self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
                    event.accept()
                    return
        
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for resizing"""
        pos = event.pos()
        
        # Handle column resizing
        if self.resizing_col is not None:
            # Calculate new column width
            x_before = sum(self.element.column_widths[:self.resizing_col + 1])
            new_width = pos.x() - (x_before - self.element.column_widths[self.resizing_col])
            if new_width > 20:  # Minimum column width
                old_width = self.element.column_widths[self.resizing_col]
                delta = new_width - old_width
                self.element.column_widths[self.resizing_col] = new_width
                # Adjust next column to maintain total width
                if self.resizing_col + 1 < len(self.element.column_widths):
                    self.element.column_widths[self.resizing_col + 1] -= delta
                    if self.element.column_widths[self.resizing_col + 1] < 20:
                        self.element.column_widths[self.resizing_col + 1] = 20
                self.redraw_table()
            event.accept()
            return
        
        # Handle row resizing
        if self.resizing_row is not None:
            # Calculate new row height
            y_before = sum(self.element.row_heights[:self.resizing_row + 1])
            new_height = pos.y() - (y_before - self.element.row_heights[self.resizing_row])
            if new_height > 15:  # Minimum row height
                old_height = self.element.row_heights[self.resizing_row]
                delta = new_height - old_height
                self.element.row_heights[self.resizing_row] = new_height
                # Adjust next row to maintain total height
                if self.resizing_row + 1 < len(self.element.row_heights):
                    self.element.row_heights[self.resizing_row + 1] -= delta
                    if self.element.row_heights[self.resizing_row + 1] < 15:
                        self.element.row_heights[self.resizing_row + 1] = 15
                self.redraw_table()
            event.accept()
            return
        
        # Handle table resizing
        if self.resizing and self.resize_handle is not None:
            rect = self.rect()
            
            if self.resize_handle == 0:  # Top-left
                new_width = rect.right() - pos.x()
                new_height = rect.bottom() - pos.y()
                if new_width > 50 and new_height > 50:
                    delta_x = rect.left() - pos.x()
                    delta_y = rect.top() - pos.y()
                    self.setRect(pos.x(), pos.y(), new_width, new_height)
                    self.setPos(self.pos().x() - delta_x, self.pos().y() - delta_y)
            elif self.resize_handle == 1:  # Top-center
                new_height = rect.bottom() - pos.y()
                if new_height > 50:
                    delta_y = rect.top() - pos.y()
                    self.setRect(rect.left(), pos.y(), rect.width(), new_height)
                    self.setPos(self.pos().x(), self.pos().y() - delta_y)
            elif self.resize_handle == 2:  # Top-right
                new_width = pos.x() - rect.left()
                new_height = rect.bottom() - pos.y()
                if new_width > 50 and new_height > 50:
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
                if new_width > 50 and new_height > 50:
                    self.setRect(rect.left(), rect.top(), new_width, new_height)
            elif self.resize_handle == 5:  # Bottom-center
                new_height = pos.y() - rect.top()
                if new_height > 50:
                    self.setRect(rect.left(), rect.top(), rect.width(), new_height)
            elif self.resize_handle == 6:  # Bottom-left
                new_width = rect.right() - pos.x()
                new_height = pos.y() - rect.top()
                if new_width > 50 and new_height > 50:
                    delta_x = rect.left() - pos.x()
                    self.setRect(pos.x(), rect.top(), new_width, new_height)
                    self.setPos(self.pos().x() - delta_x, self.pos().y())
            elif self.resize_handle == 7:  # Left-center
                new_width = rect.right() - pos.x()
                if new_width > 50:
                    delta_x = rect.left() - pos.x()
                    self.setRect(pos.x(), rect.top(), new_width, rect.height())
                    self.setPos(self.pos().x() - delta_x, self.pos().y())
            
            # Update column widths and row heights proportionally
            old_width = self.element.width
            old_height = self.element.height
            new_width = self.rect().width()
            new_height = self.rect().height()
            
            # Scale column widths
            width_ratio = new_width / old_width
            for i in range(len(self.element.column_widths)):
                self.element.column_widths[i] *= width_ratio
            
            # Scale row heights
            height_ratio = new_height / old_height
            for i in range(len(self.element.row_heights)):
                self.element.row_heights[i] *= height_ratio
            
            self.update_handle_positions()
            self.redraw_table()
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
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            event.accept()
        elif self.resizing_col is not None:
            self.resizing_col = None
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            event.accept()
        elif self.resizing_row is not None:
            self.resizing_row = None
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            event.accept()
        else:
            super().mouseReleaseEvent(event)
    
    def redraw_table(self):
        """Redraw table cells"""
        # Store existing cell properties
        cell_data = {}
        for cell in self.cell_items:
            if isinstance(cell, TableCellItem):
                cell_data[(cell.row, cell.col)] = cell.properties.copy()
        
        # Clear existing cells
        for item in self.cell_items:
            if item.scene():
                item.scene().removeItem(item)
        self.cell_items.clear()
        
        # Clear and recreate dividers
        for divider in self.col_dividers + self.row_dividers:
            if divider.scene():
                divider.scene().removeItem(divider)
        self.col_dividers.clear()
        self.row_dividers.clear()
        
        elem = self.element
        rect = self.rect()
        
        pen = QPen(QColor(elem.border_color), elem.border_width)
        
        # Draw cells
        y_pos = rect.top()
        for row in range(elem.rows):
            x_pos = rect.left()
            row_height = elem.row_heights[row]
            
            for col in range(elem.columns):
                col_width = elem.column_widths[col]
                cell = TableCellItem(row, col, x_pos, y_pos, col_width, row_height, self)
                cell.setPen(pen)
                cell.setZValue(10)
                
                # Set default background
                if row == 0:
                    cell.properties['background_color'] = elem.header_fill
                else:
                    cell.properties['background_color'] = elem.cell_fill
                
                # Restore cell data
                if (row, col) in cell_data:
                    cell.properties = cell_data[(row, col)]
                
                # Load from element cell properties
                if hasattr(elem, 'cell_properties') and (row, col) in elem.cell_properties:
                    cell.properties.update(elem.cell_properties[(row, col)])
                
                cell.apply_properties()
                self.cell_items.append(cell)
                x_pos += col_width
            
            y_pos += row_height
        
        # Recreate column dividers
        x_pos = rect.left()
        for i in range(elem.columns - 1):
            x_pos += elem.column_widths[i]
            divider = QGraphicsLineItem(x_pos, rect.top(), x_pos, rect.bottom(), self)
            divider.setPen(QPen(Qt.PenStyle.NoPen))
            divider.setCursor(QCursor(Qt.CursorShape.SplitHCursor))
            divider.setZValue(500)
            self.col_dividers.append(divider)
        
        # Recreate row dividers
        y_pos = rect.top()
        for i in range(elem.rows - 1):
            y_pos += elem.row_heights[i]
            divider = QGraphicsLineItem(rect.left(), y_pos, rect.right(), y_pos, self)
            divider.setPen(QPen(Qt.PenStyle.NoPen))
            divider.setCursor(QCursor(Qt.CursorShape.SplitVCursor))
            divider.setZValue(500)
            self.row_dividers.append(divider)
    
    def update_from_element(self):
        """Update graphics from element data"""
        elem = self.element
        self.setRect(0, 0, elem.width, elem.height)
        self.setPos(elem.x, elem.y)
        
        # Set transparent background so cells are visible
        self.setPen(QPen(Qt.PenStyle.NoPen))
        self.setBrush(QBrush(Qt.BrushStyle.NoBrush))
        
        self.redraw_table()
        self.update_handle_positions()
    
    def update_element(self):
        """Update element from graphics"""
        self.element.x = self.pos().x()
        self.element.y = self.pos().y()
        self.element.width = self.rect().width()
        self.element.height = self.rect().height()
        
        # Save cell properties
        if not hasattr(self.element, 'cell_properties'):
            self.element.cell_properties = {}
        for cell in self.cell_items:
            if isinstance(cell, TableCellItem):
                self.element.cell_properties[(cell.row, cell.col)] = cell.properties.copy()


class TableCellItem(QGraphicsRectItem):
    """Individual table cell that can be edited"""
    
    def __init__(self, row, col, x, y, width, height, parent=None):
        super().__init__(x, y, width, height, parent)
        self.row = row
        self.col = col
        self.text_item = None
        self.setAcceptHoverEvents(True)
        
        # Store original brush for hover reset
        self.original_brush = None
        
        # Cell-specific properties
        self.properties = {
            'text': '',
            'html': '',
            'font_size': 9,
            'font_family': 'Arial',
            'font_bold': False,
            'font_italic': False,
            'text_color': '#000000',
            'background_color': None,
            'h_alignment': 'Left',
            'v_alignment': 'Top'
        }
        
        self.create_text_item()
    
    def create_text_item(self):
        """Create text item for cell content"""
        self.text_item = QGraphicsTextItem(self)
        self.text_item.setTextWidth(self.rect().width() - 4)
        self.text_item.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        self.text_item.setDefaultTextColor(QColor(self.properties['text_color']))
        self.text_item.setZValue(100)
        
        self.apply_properties()
        self.update_text_position()
    
    def update_text_position(self):
        """Update text position based on alignment"""
        padding = 2
        text_rect = self.text_item.boundingRect()
        cell_rect = self.rect()
        
        # Horizontal alignment
        h_align = self.properties.get('h_alignment', 'Left')
        if h_align == 'Left':
            x = cell_rect.x() + padding
        elif h_align == 'Center':
            x = cell_rect.x() + (cell_rect.width() - text_rect.width()) / 2
        elif h_align == 'Right':
            x = cell_rect.x() + cell_rect.width() - text_rect.width() - padding
        else:  # Justify
            x = cell_rect.x() + padding
        
        # Vertical alignment
        v_align = self.properties.get('v_alignment', 'Top')
        if v_align == 'Top':
            y = cell_rect.y() + padding
        elif v_align == 'Middle':
            y = cell_rect.y() + (cell_rect.height() - text_rect.height()) / 2
        else:  # Bottom
            y = cell_rect.y() + cell_rect.height() - text_rect.height() - padding
        
        self.text_item.setPos(x, y)
        self.text_item.setTextWidth(cell_rect.width() - padding * 2)
    
    def apply_properties(self):
        """Apply stored properties to the cell"""
        if self.text_item:
            # Apply HTML if available, otherwise plain text
            if self.properties.get('html'):
                self.text_item.setHtml(self.properties['html'])
            else:
                self.text_item.setPlainText(self.properties.get('text', ''))
            
            # Apply background color
            if self.properties.get('background_color'):
                brush = QBrush(QColor(self.properties['background_color']))
                self.setBrush(brush)
                self.original_brush = brush
            
            # Apply text alignment
            doc = self.text_item.document()
            option = doc.defaultTextOption()
            
            h_align = self.properties.get('h_alignment', 'Left')
            if h_align == 'Left':
                option.setAlignment(Qt.AlignmentFlag.AlignLeft)
            elif h_align == 'Center':
                option.setAlignment(Qt.AlignmentFlag.AlignCenter)
            elif h_align == 'Right':
                option.setAlignment(Qt.AlignmentFlag.AlignRight)
            elif h_align == 'Justify':
                option.setAlignment(Qt.AlignmentFlag.AlignJustify)
            
            doc.setDefaultTextOption(option)
            self.update_text_position()
    
    def update_from_dialog(self, properties):
        """Update cell from dialog in real-time"""
        self.properties.update(properties)
        self.apply_properties()
        
        # Update parent table's element
        parent = self.parentItem()
        if parent and hasattr(parent, 'element'):
            if not hasattr(parent.element, 'cell_properties'):
                parent.element.cell_properties = {}
            parent.element.cell_properties[(self.row, self.col)] = self.properties.copy()
    
    def contextMenuEvent(self, event):
        """Show edit dialog on right-click"""
        dialog = CellEditDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_props = dialog.get_properties()
            self.properties.update(new_props)
            self.apply_properties()
            
            # Update parent table's element
            parent = self.parentItem()
            if parent and hasattr(parent, 'element'):
                if not hasattr(parent.element, 'cell_properties'):
                    parent.element.cell_properties = {}
                parent.element.cell_properties[(self.row, self.col)] = self.properties.copy()
        
        event.accept()
    
    def hoverEnterEvent(self, event):
        """Change appearance on hover"""
        # Store original brush if not already stored
        if self.original_brush is None:
            self.original_brush = self.brush()
        
        # Darken the current color
        color = self.brush().color()
        darker_color = color.darker(110)
        self.setBrush(QBrush(darker_color))
        super().hoverEnterEvent(event)
    
    def hoverLeaveEvent(self, event):
        """Restore appearance when hover ends"""
        # Restore original brush
        if self.original_brush is not None:
            self.setBrush(self.original_brush)
        else:
            # Fallback to background color from properties
            if self.properties.get('background_color'):
                self.setBrush(QBrush(QColor(self.properties['background_color'])))
        super().hoverLeaveEvent(event)
    
    def set_text(self, text):
        """Set cell text"""
        self.properties['text'] = text
        if self.text_item:
            self.text_item.setPlainText(text)
    
    def get_text(self):
        """Get cell text"""
        return self.properties.get('text', '')