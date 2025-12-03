"""
Comment box component
"""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from typing import Optional


class CommentBox:
    """Comment display widget"""

    def __init__(self, parent: tk.Widget):
        self._parent = parent
        self._label: Optional[tk.Label] = None
        self._text_widget: Optional[ScrolledText] = None

    def build(self):
        """Build comment box UI"""
        from tkinter import ttk
        
        self._label = ttk.Label(
            self._parent,
            text="Комментарий:",
            font=("Arial", 12, "bold")
        )
        self._label.pack(anchor=tk.W)

        self._text_widget = ScrolledText(
            self._parent,
            wrap=tk.WORD,
            height=8
        )
        self._text_widget.pack(fill=tk.BOTH, expand=False)
        self._text_widget.config(state=tk.DISABLED)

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

