"""
Main MHT Viewer application
"""
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from parsers.mht_parser import MHTParser
from core.slide_builder import SlideBuilder
from core.slide_manager import SlideManager
from ui.menu import MenuBar
from ui.toolbar import Toolbar
from ui.slide_viewer import SlideViewer
from ui.comment_box import CommentBox


class MHTViewerApp:
    """Main application class"""

    def __init__(self, root: tk.Tk):
        self._root = root
        self._root.title("MHT Viewer")
        
        # Configure modern theme
        self._setup_theme()
        
        self._parser = MHTParser()
        self._slide_manager = SlideManager()
        
        # UI components
        self._menu_bar: Optional[MenuBar] = None
        self._toolbar: Optional[Toolbar] = None
        self._slide_viewer: Optional[SlideViewer] = None
        self._comment_box: Optional[CommentBox] = None
        
        self._build_ui()
    
    def _setup_theme(self):
        """Setup modern theme and styling"""
        style = ttk.Style()
        
        # Use a modern theme (clam is more customizable)
        style.theme_use("clam")
        
        # Modern color scheme
        bg_color = "#F5F5F5"  # Light gray background
        fg_color = "#2C3E50"  # Dark blue-gray text
        accent_color = "#3498DB"  # Modern blue
        hover_color = "#2980B9"  # Darker blue for hover
        border_color = "#BDC3C7"  # Light gray border
        
        # Configure root window
        self._root.configure(bg=bg_color)
        self._root.geometry("1200x800")  # Set default size
        
        # Configure ttk styles
        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, foreground=fg_color, font=("Segoe UI", 10))
        
        # Standard button style
        style.configure("TButton", 
                       font=("Segoe UI", 10),
                       padding=(12, 8),
                       relief="flat",
                       borderwidth=0,
                       cursor="hand2")
        style.map("TButton",
                 background=[("active", hover_color), ("!disabled", accent_color)],
                 foreground=[("active", "white"), ("!disabled", "white")],
                 relief=[("pressed", "sunken")])
        
        # Accent button style (for primary actions)
        style.configure("Accent.TButton",
                       font=("Segoe UI", 10, "bold"),
                       padding=(16, 10),
                       relief="flat",
                       borderwidth=0,
                       cursor="hand2")
        style.map("Accent.TButton",
                 background=[("active", hover_color), ("!disabled", accent_color)],
                 foreground=[("active", "white"), ("!disabled", "white")],
                 relief=[("pressed", "sunken")])
        
        # Configure disabled button style
        style.map("TButton",
                 background=[("disabled", "#E0E0E0")],
                 foreground=[("disabled", "#9E9E9E")],
                 cursor=[("disabled", "arrow")])
        style.map("Accent.TButton",
                 background=[("disabled", "#E0E0E0")],
                 foreground=[("disabled", "#9E9E9E")],
                 cursor=[("disabled", "arrow")])
        
        # Configure entry and text widgets
        style.configure("TEntry", 
                       fieldbackground="white",
                       borderwidth=1,
                       relief="solid",
                       padding=5)
        style.configure("TText", 
                       fieldbackground="white",
                       borderwidth=1,
                       relief="solid")

    def _build_ui(self):
        """Build user interface"""
        # Menu
        self._menu_bar = MenuBar(self._root)
        self._menu_bar.build(open_callback=self._open_file)

        # Toolbar
        self._toolbar = Toolbar(self._root)
        self._toolbar.build(
            open_callback=self._open_file,
            prev_callback=self._prev_slide,
            next_callback=self._next_slide
        )

        # Content area with modern padding
        content = ttk.Frame(self._root, padding=15)
        content.pack(fill=tk.BOTH, expand=True)

        # Slide viewer
        self._slide_viewer = SlideViewer(content)
        self._slide_viewer.build()

        # Comment box
        self._comment_box = CommentBox(content)
        self._comment_box.build()

    def _open_file(self):
        """Open MHT file"""
        path = filedialog.askopenfilename(
            title="Выберите MHT файл",
            filetypes=[("MHT файлы", "*.mht;*.mhtml"), ("Все файлы", "*.*")]
        )
        if not path:
            return

        try:
            with open(path, "rb") as fh:
                parts = self._parser.parse(fh.read())
        except Exception as exc:
            messagebox.showerror("Ошибка", f"Не удалось прочитать файл:\n{exc}")
            return

        slides = SlideBuilder.build_slides(parts)
        if not slides:
            messagebox.showwarning("Нет данных", "Не удалось извлечь слайды из файла.")
            self._update_ui_state(False)
            return

        self._slide_manager.load_slides(slides)
        self._update_ui_state(True)
        self._show_slide()
        self._root.title(f"MHT Viewer — {os.path.basename(path)}")

    def _update_ui_state(self, has_slides: bool):
        """Update UI state based on slides availability"""
        self._toolbar.set_navigation_enabled(has_slides)
        status_text = (
            f"Найдено слайдов: {self._slide_manager.count}"
            if has_slides
            else "Нет слайдов"
        )
        self._toolbar.set_status(status_text)

    def _prev_slide(self):
        """Show previous slide"""
        slide = self._slide_manager.previous()
        if slide:
            self._show_slide()

    def _next_slide(self):
        """Show next slide"""
        slide = self._slide_manager.next()
        if slide:
            self._show_slide()

    def _show_slide(self):
        """Display current slide"""
        slide = self._slide_manager.current_slide
        if not slide:
            return

        # Update title
        title = f"Слайд {self._slide_manager.get_slide_number()}/{self._slide_manager.count} — {slide.title}"
        self._slide_viewer.set_title(title)

        # Display media
        if slide.has_media():
            self._slide_viewer.display_image(slide.media)
        else:
            preview = slide.comment[:500] if slide.comment else "Нет изображения."
            self._slide_viewer.display_text(preview)

        # Display comment
        self._comment_box.set_text(slide.comment)

    def run(self):
        """Start application main loop"""
        self._root.mainloop()

