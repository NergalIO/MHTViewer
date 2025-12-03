"""
Comment box component
"""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from typing import Optional

from utils.theme_manager import ThemeColors


class CommentBox:
    """Comment display widget"""

    def __init__(self, parent: tk.Widget):
        self._parent = parent
        self._label: Optional[tk.Label] = None
        self._text_widget: Optional[ScrolledText] = None

    def build(self):
        """Build comment box UI"""
        from tkinter import ttk
        
        # Modern label styling
        label_frame = ttk.Frame(self._parent)
        label_frame.pack(anchor=tk.W, fill=tk.X, pady=(0, 8))
        
        self._label = ttk.Label(
            label_frame,
            text="Комментарий:",
            font=("Segoe UI", 11, "bold")
        )
        self._label.pack(anchor=tk.W)

        # Modern text widget with better styling
        text_frame = ttk.Frame(self._parent)
        text_frame.pack(fill=tk.BOTH, expand=False)
        
        self._text_widget = ScrolledText(
            text_frame,
            wrap=tk.WORD,
            height=8,
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg="#2C3E50",
            relief=tk.FLAT,
            borderwidth=2,
            highlightthickness=2,
            highlightbackground="#E0E0E0",
            highlightcolor="#3498DB",
            padx=10,
            pady=10,
            insertbackground="#3498DB"
        )
        self._text_widget.pack(fill=tk.BOTH, expand=False)
        self._text_widget.config(state=tk.DISABLED)
        
        # Store colors reference
        self._colors: Optional[ThemeColors] = None

    def set_text(self, text: str):
        """
        Set comment text
        
        Args:
            text: Comment text to display
        """
        if not self._text_widget:
            return

        self._text_widget.config(state=tk.NORMAL)
        self._text_widget.delete("1.0", tk.END)
        self._text_widget.insert(tk.END, text or "Комментарий отсутствует.")
        self._text_widget.config(state=tk.DISABLED)
    
    def update_theme(self, colors: ThemeColors):
        """Update theme colors"""
        self._colors = colors
        if self._label:
            self._label.config(foreground=colors.fg_primary)
        if self._text_widget:
            self._text_widget.config(
                bg=colors.bg_tertiary,
                fg=colors.fg_primary,
                highlightbackground=colors.border,
                highlightcolor=colors.border_focus,
                insertbackground=colors.accent
            )

