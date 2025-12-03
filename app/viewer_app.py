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
from utils.theme_manager import ThemeManager


class MHTViewerApp:
    """Main application class"""

    def __init__(self, root: tk.Tk):
        self._root = root
        self._root.title("MHT Viewer")
        
        # Initialize theme manager
        self._theme_manager = ThemeManager()
        self._theme_manager.add_listener(self._on_theme_changed)
        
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
        self._apply_theme()
    
    def _apply_theme(self):
        """Apply current theme colors"""
        style = ttk.Style()
        
        # Use a modern theme (clam is more customizable)
        style.theme_use("clam")
        
        colors = self._theme_manager.colors
        
        # Configure root window
        self._root.configure(bg=colors.bg_primary)
        self._root.geometry("1200x800")  # Set default size
        
        # Configure ttk styles
        style.configure("TFrame", background=colors.bg_primary)
        style.configure("TLabel", background=colors.bg_primary, foreground=colors.fg_primary, font=("Segoe UI", 10))
        
        # Standard button style
        style.configure("TButton", 
                       font=("Segoe UI", 10),
                       padding=(12, 8),
                       relief="flat",
                       borderwidth=0,
                       cursor="hand2")
        style.map("TButton",
                 background=[("active", colors.accent_hover), ("!disabled", colors.accent)],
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
                 background=[("active", colors.accent_hover), ("!disabled", colors.accent)],
                 foreground=[("active", "white"), ("!disabled", "white")],
                 relief=[("pressed", "sunken")])
        
        # Configure disabled button style
        style.map("TButton",
                 background=[("disabled", colors.disabled_bg)],
                 foreground=[("disabled", colors.disabled_fg)],
                 cursor=[("disabled", "arrow")])
        style.map("Accent.TButton",
                 background=[("disabled", colors.disabled_bg)],
                 foreground=[("disabled", colors.disabled_fg)],
                 cursor=[("disabled", "arrow")])
        
        # Configure entry and text widgets
        style.configure("TEntry", 
                       fieldbackground=colors.bg_tertiary,
                       foreground=colors.fg_primary,
                       borderwidth=1,
                       relief="solid",
                       padding=5)
        style.configure("TText", 
                       fieldbackground=colors.bg_tertiary,
                       foreground=colors.fg_primary,
                       borderwidth=1,
                       relief="solid")
        
        # Toolbar frame style
        style.configure("Toolbar.TFrame", 
                       background=colors.bg_secondary,
                       relief="flat",
                       borderwidth=0)
    
    def _on_theme_changed(self, theme: str):
        """Handle theme change"""
        self._apply_theme()
        
        # Update UI components
        if self._menu_bar:
            self._menu_bar.update_theme(self._theme_manager.colors)
        if self._toolbar:
            self._toolbar.update_theme(self._theme_manager.colors)
        if self._slide_viewer:
            self._slide_viewer.update_theme(self._theme_manager.colors)
        if self._comment_box:
            self._comment_box.update_theme(self._theme_manager.colors)
    
    def toggle_theme(self):
        """Toggle between light and dark themes"""
        self._theme_manager.toggle_theme()

    def _build_ui(self):
        """Build user interface"""
        # Menu
        self._menu_bar = MenuBar(self._root)
        self._menu_bar.build(
            open_callback=self._open_file,
            toggle_theme_callback=self.toggle_theme
        )
        self._menu_bar.update_theme(self._theme_manager.colors)

        # Toolbar
        self._toolbar = Toolbar(self._root)
        self._toolbar.build(
            open_callback=self._open_file,
            prev_callback=self._prev_slide,
            next_callback=self._next_slide
        )
        self._toolbar.update_theme(self._theme_manager.colors)

        # Content area with modern padding
        content = ttk.Frame(self._root, padding=15)
        content.pack(fill=tk.BOTH, expand=True)

        # Slide viewer
        self._slide_viewer = SlideViewer(content)
        self._slide_viewer.build()
        self._slide_viewer.update_theme(self._theme_manager.colors)

        # Comment box
        self._comment_box = CommentBox(content)
        self._comment_box.build()
        self._comment_box.update_theme(self._theme_manager.colors)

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
        slide_id = self._slide_manager.current_index
        if slide.has_media():
            self._slide_viewer.display_image(slide.media, slide_id=slide_id)
        else:
            preview = slide.comment[:500] if slide.comment else "Нет изображения."
            self._slide_viewer.display_text(preview, slide_id=slide_id)

        # Display comment
        self._comment_box.set_text(slide.comment)

    def run(self):
        """Start application main loop"""
        self._root.mainloop()

