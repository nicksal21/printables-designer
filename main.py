"""
Stationery Designer - Main Entry Point
A PyQt6 application for designing printable stationery
"""

import sys
from PyQt6.QtWidgets import QApplication
from main_window import MainWindow


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Stationery Designer")
    app.setOrganizationName("StationeryDesigner")
    app.setApplicationDisplayName("Stationery Designer")
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Start event loop
    sys.exit(app.exec())


if __name__ == '__main__':
    main()