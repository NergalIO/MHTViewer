"""
Slide viewer component with zoom and pan support
"""
import tkinter as tk
from typing import Optional, TYPE_CHECKING

from image.image_handler import ImageHandler
from image.zoom_controller import ZoomController

if TYPE_CHECKING:
    from PIL import Image


class SlideViewer:
    """Canvas-based slide viewer with zoom and pan"""

    def __init__(self, parent: tk.Widget):
        self._parent = parent
        self._canvas: Optional[tk.Canvas] = None
        self._title_label: Optional[tk.Label] = None
        self._zoom_controller = ZoomController()
        self._current_image: Optional[Image.Image] = None
        self._current_photo: Optional[tk.PhotoImage] = None
        self._canvas_image_id: Optional[int] = None

    def build(self) -> tk.Widget:
        """
        Build slide viewer UI
        
        Returns:
            Canvas widget
        """
        from tkinter import ttk
        
        # Modern title label with better styling
        title_frame = ttk.Frame(self._parent)
        title_frame.pack(anchor=tk.W, fill=tk.X, pady=(0, 10))
        
        self._title_label = ttk.Label(
            title_frame, 
            text="Слайд", 
            font=("Segoe UI", 13, "bold"),
            foreground="#2C3E50"
        )
        self._title_label.pack(anchor=tk.W)

        # Modern canvas with rounded appearance
        canvas_frame = ttk.Frame(self._parent, relief="flat")
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self._canvas = tk.Canvas(
            canvas_frame,
            bg="#FFFFFF",
            highlightthickness=2,
            highlightbackground="#E0E0E0",
            highlightcolor="#3498DB",
            relief=tk.FLAT,
            cursor="crosshair"
        )
        self._canvas.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        # Bind events
        self._canvas.bind("<ButtonPress-1>", self._on_pan_start)
        self._canvas.bind("<B1-Motion>", self._on_pan_move)
        self._canvas.bind("<MouseWheel>", self._on_zoom)  # Windows/macOS
        self._canvas.bind("<Button-4>", self._on_zoom_linux)  # Linux up
        self._canvas.bind("<Button-5>", self._on_zoom_linux)  # Linux down

        return self._canvas

    def display_image(self, image_data: bytes):
        """
        Display image from bytes
        
        Args:
            image_data: Image bytes
        """
        if not ImageHandler.is_available():
            self._show_error("PIL не установлен. Установите pillow для отображения изображений.")
            return

        image = ImageHandler.open_image(image_data)
        if not image:
            self._show_error("Не удалось открыть изображение.")
            return

        self._current_image = image
        self._zoom_controller.reset()
        self._redraw_image()

    def display_text(self, text: str):
        """
        Display text content
        
        Args:
            text: Text to display
        """
        self._current_image = None
        self._zoom_controller.reset()
        self._canvas.delete("all")
        preview = text[:500] or "Нет изображения."
        
        # Modern text display with better formatting
        self._canvas.create_text(
            20, 20,
            anchor="nw",
            fill="#2C3E50",
            font=("Segoe UI", 11),
            width=self._canvas.winfo_width() - 40 if self._canvas.winfo_width() > 1 else 500,
            text=preview
        )

    def set_title(self, text: str):
        """Set slide title"""
        if self._title_label:
            self._title_label.config(text=text)

    def _show_error(self, message: str):
        """Show error message on canvas"""
        self._canvas.delete("all")
        # Modern error message styling
        self._canvas.create_text(
            20, 20,
            anchor="nw",
            fill="#E74C3C",
            font=("Segoe UI", 11),
            width=self._canvas.winfo_width() - 40 if self._canvas.winfo_width() > 1 else 500,
            text=message
        )

    def _redraw_image(self):
        """Redraw image with current zoom"""
        if not self._current_image:
            return

        # Calculate scaled size
        original_size = (self._current_image.width, self._current_image.height)
        scaled_size = self._zoom_controller.get_scaled_size(original_size)

        # Resize image
        resized = ImageHandler.resize_image(
            self._current_image,
            scaled_size,
            ImageHandler.get_resample_filter()
        )
        self._current_photo = ImageHandler.to_photo_image(resized)

        # Update canvas
        self._canvas.delete("all")
        self._canvas_image_id = self._canvas.create_image(
            0, 0,
            image=self._current_photo,
            anchor="nw"
        )
        self._canvas.config(scrollregion=(0, 0, scaled_size[0], scaled_size[1]))

    def _on_pan_start(self, event):
        """Handle pan start"""
        self._canvas.scan_mark(event.x, event.y)

    def _on_pan_move(self, event):
        """Handle pan move"""
        self._canvas.scan_dragto(event.x, event.y, gain=1)

    def _on_zoom(self, event):
        """Handle zoom (Windows/macOS)"""
        if not self._current_image:
            return
        direction = 1 if event.delta > 0 else -1
        self._apply_zoom(direction, event)

    def _on_zoom_linux(self, event):
        """Handle zoom (Linux)"""
        if not self._current_image:
            return
        direction = 1 if event.num == 4 else -1
        self._apply_zoom(direction, event)

    def _apply_zoom(self, direction: int, event):
        """Apply zoom with cursor point preservation"""
        factor = self._zoom_controller.compute_zoom_factor(direction)
        old_zoom = self._zoom_controller.zoom

        if not self._zoom_controller.apply_zoom(factor):
            return

        self._redraw_image()

        # Calculate pan offset to keep point under cursor
        canvas_x = self._canvas.canvasx(event.x)
        canvas_y = self._canvas.canvasy(event.y)
        original_size = (self._current_image.width, self._current_image.height)
        scaled_size = self._zoom_controller.get_scaled_size(original_size)
        canvas_size = (
            self._canvas.winfo_width() or 1,
            self._canvas.winfo_height() or 1
        )

        frac_x, frac_y = self._zoom_controller.calculate_pan_offset(
            event.x,
            event.y,
            canvas_x,
            canvas_y,
            old_zoom,
            scaled_size,
            canvas_size
        )

        self._canvas.xview_moveto(frac_x)
        self._canvas.yview_moveto(frac_y)

