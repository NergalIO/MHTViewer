"""
Toolbar component
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from utils.theme_manager import ThemeColors


class Toolbar:
    """Application toolbar"""

    def __init__(self, parent: tk.Widget):
        self._parent = parent
        self._frame: Optional[ttk.Frame] = None
        self._open_btn: Optional[ttk.Button] = None
        self._prev_btn: Optional[ttk.Button] = None
        self._next_btn: Optional[ttk.Button] = None
        self._status_lbl: Optional[ttk.Label] = None

    def build(
        self,
        open_callback: Callable,
        prev_callback: Callable,
        next_callback: Callable
    ):
        """
        Build toolbar
        
        Args:
            open_callback: Callback for open button
            prev_callback: Callback for previous button
            next_callback: Callback for next button
        """
        # Modern toolbar with subtle border
        style = ttk.Style()
        style.configure("Toolbar.TFrame", 
                       background="#FFFFFF",
                       relief="flat",
                       borderwidth=0)
        
        self._frame = ttk.Frame(self._parent, padding=12, style="Toolbar.TFrame")
        self._frame.pack(side=tk.TOP, fill=tk.X, padx=0, pady=0)
        
        # Add subtle bottom border using a separator
        separator = ttk.Separator(self._parent, orient=tk.HORIZONTAL)
        separator.pack(side=tk.TOP, fill=tk.X, padx=0, pady=0)

        # Button container
        button_frame = ttk.Frame(self._frame)
        button_frame.pack(side=tk.LEFT)

        # Modern open button with icon-like styling
        self._open_btn = ttk.Button(
            button_frame, 
            text="📁 Открыть файл", 
            command=open_callback,
            style="Accent.TButton"
        )
        self._open_btn.pack(side=tk.LEFT, padx=(0, 8))

        # Navigation buttons with modern styling
        nav_frame = ttk.Frame(button_frame)
        nav_frame.pack(side=tk.LEFT, padx=(8, 0))
        
        self._prev_btn = ttk.Button(
            nav_frame,
            text="◀ Назад",
            command=prev_callback,
            state=tk.DISABLED,
            width=12
        )
        self._prev_btn.pack(side=tk.LEFT, padx=(0, 4))

        self._next_btn = ttk.Button(
            nav_frame,
            text="Вперёд ▶",
            command=next_callback,
            state=tk.DISABLED,
            width=12
        )
        self._next_btn.pack(side=tk.LEFT)

        # Modern status label with better styling
        status_frame = ttk.Frame(self._frame)
        status_frame.pack(side=tk.RIGHT, padx=(0, 8))
        
        self._status_lbl = ttk.Label(
            status_frame, 
            text="Файл не загружен",
            font=("Segoe UI", 9)
        )
        self._status_lbl.pack(side=tk.RIGHT)
        
        # Store colors reference
        self._colors: Optional[ThemeColors] = None

    def set_navigation_enabled(self, enabled: bool):
        """Enable or disable navigation buttons"""
        state = tk.NORMAL if enabled else tk.DISABLED
        if self._prev_btn:
            self._prev_btn.config(state=state)
        if self._next_btn:
            self._next_btn.config(state=state)

    def set_status(self, text: str):
        """Update status label text"""
        if self._status_lbl:
            self._status_lbl.config(text=text)
    
    def update_theme(self, colors: ThemeColors):
        """Update theme colors"""
        self._colors = colors
        if self._status_lbl:
            self._status_lbl.config(foreground=colors.fg_secondary)

    @property
    def frame(self) -> Optional[ttk.Frame]:
        """Get toolbar frame"""
        return self._frame

