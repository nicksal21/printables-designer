"""
Main application window
"""

import os
import json
from PyQt6.QtWidgets import (
    QMainWindow, QToolBar, QMessageBox, QFileDialog, QDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QKeySequence, QTransform, QPainter, QColor
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog

from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.lib import colors as rl_colors

from settings import Settings
from canvas import CanvasView
from dialogs import PropertyPanel, PageSizeDialog, GridSettingsDialog
from models import (
    RectangleElement, TextElement, LineElement, TableElement,
    HeaderElement, DividerElement, DesignElement, PageOrientation
)


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.settings = Settings()
        self.current_file = None
        
        self.setup_ui()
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
        
        # Connect element changed signal to update property panel
        self.canvas.element_changed.connect(self.on_element_changed)
        
        # Connect cell selected signal
        self.canvas.cell_selected.connect(self.property_panel.set_cell)
        
        # Create menus and toolbars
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
    
    def on_element_changed(self):
        """Handle element property changes from canvas manipulation"""
        if self.property_panel.current_element:
            self.property_panel.update_from_element()
    
    def on_selection_changed(self):
        """Handle selection change in canvas"""
        result = self.canvas.get_selected_element()
        if result:
            element, graphics = result
            # Set property panel reference in graphics item
            if hasattr(graphics, 'property_panel'):
                graphics.property_panel = self.property_panel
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
                
                c = pdf_canvas.Canvas(filename, pagesize=(page_width, page_height))
                
                # Draw elements
                for element, graphics in self.canvas.graphics_elements:
                    if hasattr(graphics, 'update_element'):
                        graphics.update_element()
                    
                    self.draw_element_pdf(c, element, page_height)
                
                c.save()
                QMessageBox.information(self, "Success", "PDF exported successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error exporting PDF: {str(e)}")
    
    def draw_element_pdf(self, c, element, page_height):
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
    
    def qcolor_to_reportlab(self, color_str):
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
        
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            painter = QPainter(printer)
            self.canvas.scene.render(painter)
            painter.end()