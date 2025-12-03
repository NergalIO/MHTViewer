"""
Theme management module for light and dark themes
"""
from dataclasses import dataclass
from typing import Callable, List, Optional


@dataclass
class ThemeColors:
    """Color scheme for a theme"""
    # Background colors
    bg_primary: str  # Main background
    bg_secondary: str  # Secondary background (toolbar, panels)
    bg_tertiary: str  # Tertiary background (canvas, text fields)
    
    # Text colors
    fg_primary: str  # Primary text
    fg_secondary: str  # Secondary text (status, labels)
    
    # Accent colors
    accent: str  # Primary accent color
    accent_hover: str  # Accent hover color
    
    # Border colors
    border: str  # Standard border
    border_focus: str  # Focus border
    
    # Special colors
    error: str  # Error text color
    disabled_bg: str  # Disabled background
    disabled_fg: str  # Disabled foreground


class ThemeManager:
    """Manages application themes"""
    
    LIGHT = "light"
    DARK = "dark"
    
    def __init__(self):
        self._current_theme = self.LIGHT
        self._listeners: List[Callable[[str], None]] = []
        
        # Define color schemes
        self._themes = {
            self.LIGHT: ThemeColors(
                bg_primary="#F5F5F5",
                bg_secondary="#FFFFFF",
                bg_tertiary="#FFFFFF",
                fg_primary="#2C3E50",
                fg_secondary="#7F8C8D",
                accent="#3498DB",
                accent_hover="#2980B9",
                border="#E0E0E0",
                border_focus="#3498DB",
                error="#E74C3C",
                disabled_bg="#E0E0E0",
                disabled_fg="#9E9E9E"
            ),
            self.DARK: ThemeColors(
                bg_primary="#1E1E1E",
                bg_secondary="#2D2D2D",
                bg_tertiary="#252525",
                fg_primary="#E0E0E0",
                fg_secondary="#B0B0B0",
                accent="#5DADE2",
                accent_hover="#3498DB",
                border="#404040",
                border_focus="#5DADE2",
                error="#E74C3C",
                disabled_bg="#404040",
                disabled_fg="#707070"
            )
        }
    
    @property
    def current_theme(self) -> str:
        """Get current theme name"""
        return self._current_theme
    
    @property
    def colors(self) -> ThemeColors:
        """Get current theme colors"""
        return self._themes[self._current_theme]
    
    def set_theme(self, theme: str):
        """
        Set application theme
        
        Args:
            theme: Theme name (LIGHT or DARK)
        """
        if theme not in self._themes:
            raise ValueError(f"Unknown theme: {theme}")
        
        self._current_theme = theme
        
        # Notify listeners
        for listener in self._listeners:
            listener(theme)
    
    def toggle_theme(self):
        """Toggle between light and dark themes"""
        new_theme = self.DARK if self._current_theme == self.LIGHT else self.LIGHT
        self.set_theme(new_theme)
    
    def add_listener(self, callback: Callable[[str], None]):
        """
        Add theme change listener
        
        Args:
            callback: Function to call when theme changes
        """
        self._listeners.append(callback)
    
    def remove_listener(self, callback: Callable[[str], None]):
        """
        Remove theme change listener
        
        Args:
            callback: Function to remove
        """
        if callback in self._listeners:
            self._listeners.remove(callback)

