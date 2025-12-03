"""
Menu bar component
"""
import tkinter as tk
from typing import Callable, Optional

from utils.theme_manager import ThemeColors


class MenuBar:
    """Application menu bar"""

    def __init__(self, root: tk.Tk):
        self._root = root
        self._menu_bar: Optional[tk.Menu] = None
        self._open_callback: Optional[Callable] = None
        self._toggle_theme_callback: Optional[Callable] = None
        self._colors: Optional[ThemeColors] = None

    def build(self, open_callback: Callable, quit_callback: Optional[Callable] = None, toggle_theme_callback: Optional[Callable] = None):
        """
        Build menu bar
        
        Args:
            open_callback: Callback for open file action
            quit_callback: Callback for quit action (defaults to root.quit)
            toggle_theme_callback: Callback for toggle theme action
        """
        self._open_callback = open_callback
        self._toggle_theme_callback = toggle_theme_callback
        self._menu_bar = tk.Menu(self._root, tearoff=0, font=("Segoe UI", 9))
        
        # Use default colors initially, will be updated by update_theme
        self._update_menu_colors()
        
        file_menu = tk.Menu(self._menu_bar, tearoff=0, font=("Segoe UI", 9))
        self._update_submenu_colors(file_menu)
        file_menu.add_command(label="Открыть...", command=open_callback, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(
            label="Выход", 
            command=quit_callback if quit_callback else self._root.quit,
            accelerator="Ctrl+Q"
        )
        self._menu_bar.add_cascade(label="Файл", menu=file_menu)
        
        # View menu with theme toggle
        view_menu = tk.Menu(self._menu_bar, tearoff=0, font=("Segoe UI", 9))
        self._update_submenu_colors(view_menu)
        if toggle_theme_callback:
            view_menu.add_command(
                label="Переключить тему", 
                command=toggle_theme_callback,
                accelerator="Ctrl+T"
            )
        self._menu_bar.add_cascade(label="Вид", menu=view_menu)
        
        # Add keyboard shortcuts
        self._root.bind("<Control-o>", lambda e: open_callback())
        self._root.bind("<Control-q>", lambda e: (quit_callback if quit_callback else self._root.quit)())
        if toggle_theme_callback:
            self._root.bind("<Control-t>", lambda e: toggle_theme_callback())
        
        self._root.config(menu=self._menu_bar)
    
    def _update_menu_colors(self):
        """Update menu bar colors"""
        colors = self._colors if self._colors else ThemeColors(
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
        )
        
        if self._menu_bar:
            self._menu_bar.configure(
                bg=colors.bg_secondary,
                fg=colors.fg_primary,
                activebackground=colors.accent,
                activeforeground="white",
                selectcolor=colors.accent
            )
    
    def _update_submenu_colors(self, menu: tk.Menu):
        """Update submenu colors"""
        colors = self._colors if self._colors else ThemeColors(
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
        )
        
        menu.configure(
            bg=colors.bg_secondary,
            fg=colors.fg_primary,
            activebackground=colors.accent,
            activeforeground="white",
            selectcolor=colors.accent
        )
    
    def update_theme(self, colors: ThemeColors):
        """Update theme colors"""
        self._colors = colors
        self._update_menu_colors()
        
        # Update all submenus
        if self._menu_bar:
            for i in range(self._menu_bar.index(tk.END) + 1):
                try:
                    menu = self._menu_bar.nametowidget(self._menu_bar.entryconfig(i)['menu'][4])
                    self._update_submenu_colors(menu)
                except (tk.TclError, KeyError, IndexError):
                    pass

