"""
Toolbar component
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional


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
        self._frame = ttk.Frame(self._parent, padding=5)
        self._frame.pack(side=tk.TOP, fill=tk.X)

        self._open_btn = ttk.Button(
            self._frame, 
            text="Открыть файл", 
            command=open_callback
        )
        self._open_btn.pack(side=tk.LEFT, padx=(0, 10))

        self._prev_btn = ttk.Button(
            self._frame,
            text="⟵ Назад",
            command=prev_callback,
            state=tk.DISABLED
        )
        self._prev_btn.pack(side=tk.LEFT)

        self._next_btn = ttk.Button(
            self._frame,
            text="Вперёд ⟶",
            command=next_callback,
            state=tk.DISABLED
        )
        self._next_btn.pack(side=tk.LEFT, padx=(10, 0))

        self._status_lbl = ttk.Label(self._frame, text="Файл не загружен")
        self._status_lbl.pack(side=tk.RIGHT)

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

    @property
    def frame(self) -> Optional[ttk.Frame]:
        """Get toolbar frame"""
        return self._frame

