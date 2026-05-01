"""
Application settings manager
"""

import json
import os
from models import GridUnit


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