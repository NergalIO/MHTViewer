"""
Menu bar component
"""
import tkinter as tk
from typing import Callable, Optional


class MenuBar:
    """Application menu bar"""

    def __init__(self, root: tk.Tk):
        self._root = root
        self._menu_bar: Optional[tk.Menu] = None
        self._open_callback: Optional[Callable] = None

    def build(self, open_callback: Callable, quit_callback: Optional[Callable] = None):
        """
        Build menu bar
        
        Args:
            open_callback: Callback for open file action
            quit_callback: Callback for quit action (defaults to root.quit)
        """
        self._open_callback = open_callback
        self._menu_bar = tk.Menu(self._root, tearoff=0, font=("Segoe UI", 9))
        
        # Configure menu colors
        self._menu_bar.configure(
            bg="#FFFFFF",
            fg="#2C3E50",
            activebackground="#3498DB",
            activeforeground="white",
            selectcolor="#3498DB"
        )
        
        file_menu = tk.Menu(self._menu_bar, tearoff=0, font=("Segoe UI", 9))
        file_menu.configure(
            bg="#FFFFFF",
            fg="#2C3E50",
            activebackground="#3498DB",
            activeforeground="white",
            selectcolor="#3498DB"
        )
        file_menu.add_command(label="Открыть...", command=open_callback, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(
            label="Выход", 
            command=quit_callback if quit_callback else self._root.quit,
            accelerator="Ctrl+Q"
        )
        self._menu_bar.add_cascade(label="Файл", menu=file_menu)
        
        # Add keyboard shortcuts
        self._root.bind("<Control-o>", lambda e: open_callback())
        self._root.bind("<Control-q>", lambda e: (quit_callback if quit_callback else self._root.quit)())
        
        self._root.config(menu=self._menu_bar)

