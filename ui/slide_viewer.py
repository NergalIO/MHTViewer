"""
Slide viewer component with zoom and pan support
"""
import tkinter as tk
import time
from typing import Optional, TYPE_CHECKING, Tuple
from dataclasses import dataclass

from image.image_handler import ImageHandler
from image.zoom_controller import ZoomController
from utils.theme_manager import ThemeColors

if TYPE_CHECKING:
    from PIL import Image


@dataclass
class SlideViewState:
    """View state for a slide (zoom and scroll position)"""
    zoom: float = 1.0
    scroll_x: float = 0.0  # Fraction of horizontal scroll (0.0 to 1.0)
    scroll_y: float = 0.0  # Fraction of vertical scroll (0.0 to 1.0)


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
        self._last_text: Optional[str] = None  # Store last displayed text
        self._current_slide_id: Optional[int] = None  # Current slide index
        self._view_state: SlideViewState = SlideViewState()
        
        # Smooth scroll state (lerp)
        self._target_scroll_x: float = 0.0
        self._target_scroll_y: float = 0.0
        self._current_scroll_x: float = 0.0
        self._current_scroll_y: float = 0.0
        self._is_scrolling: bool = False
        self._scroll_lerp_speed: float = 0.15  # Lerp speed (0.0 to 1.0), higher = faster
        self._scroll_animation_id: Optional[str] = None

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
            font=("Segoe UI", 13, "bold")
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
        
        # Store colors reference
        self._colors: Optional[ThemeColors] = None

        # Bind events
        self._canvas.bind("<ButtonPress-1>", self._on_pan_start)
        self._canvas.bind("<B1-Motion>", self._on_pan_move)
        self._canvas.bind("<MouseWheel>", self._on_zoom)  # Windows/macOS
        self._canvas.bind("<Button-4>", self._on_zoom_linux)  # Linux up
        self._canvas.bind("<Button-5>", self._on_zoom_linux)  # Linux down
        
        # Bind scroll events to save position
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        
        # Track scroll position changes
        self._canvas.bind("<ButtonRelease-1>", self._on_pan_end)
        
        # Bind scrollbar events to save position
        self._canvas.bind("<Button-4>", self._on_wheel_scroll)  # Linux scroll up
        self._canvas.bind("<Button-5>", self._on_wheel_scroll)  # Linux scroll down
        
        # Save scroll position periodically
        self._schedule_scroll_save()
        
        # Start smooth scroll animation loop
        self._animate_scroll()

        return self._canvas

    def display_image(self, image_data: bytes, slide_id: Optional[int] = None):
        """
        Display image from bytes
        
        Args:
            image_data: Image bytes
            slide_id: Slide index for state management
        """
        if not ImageHandler.is_available():
            self._show_error("PIL не установлен. Установите pillow для отображения изображений.")
            return

        image = ImageHandler.open_image(image_data)
        if not image:
            self._show_error("Не удалось открыть изображение.")
            return

        # Save current state BEFORE switching slides
        # This is critical - we must save the state of the current slide before changing to a new one
        if self._current_image is not None:
            # Force save current state with current zoom and scroll
            scroll_x, scroll_y = self._get_scroll_position()
            self._view_state.zoom = self._zoom_controller.zoom  # Save current zoom
            self._view_state.scroll_x = scroll_x
            self._view_state.scroll_y = scroll_y

        # Set new slide
        self._current_image = image
        self._current_slide_id = slide_id
        
        # Restore state for the new slide
        # Use the single _view_state which persists across slides
        self._zoom_controller._zoom = self._view_state.zoom
        
        # Set scroll positions from saved state
        self._target_scroll_x = self._view_state.scroll_x
        self._target_scroll_y = self._view_state.scroll_y
        self._current_scroll_x = self._view_state.scroll_x
        self._current_scroll_y = self._view_state.scroll_y

        # Redraw image - it will use _view_state.scroll_x/y from _redraw_image
        self._redraw_image(preserve_scroll=True)

        # Double-check scroll position after canvas is fully ready
        # Use a closure to capture the values
        saved_scroll_x = self._view_state.scroll_x
        saved_scroll_y = self._view_state.scroll_y
        self._canvas.after(50, lambda: self._restore_scroll_position(saved_scroll_x, saved_scroll_y))

    def display_text(self, text: str, slide_id: Optional[int] = None):
        """
        Display text content
        
        Args:
            text: Text to display
            slide_id: Slide index (not used for text, but for consistency)
        """
        # Save current state before switching if we had an image
        if self._current_slide_id is not None and self._current_image is not None:
            self._save_current_state()
        
        self._current_image = None
        self._current_slide_id = None  # Don't save state for text-only slides
        self._zoom_controller.reset()
        self._last_text = text  # Store text for theme updates
        self._canvas.delete("all")
        preview = text[:500] if text else "Нет изображения."
        
        # Modern text display with better formatting
        text_color = self._colors.fg_primary if self._colors else "#2C3E50"
        self._canvas.create_text(
            20, 20,
            anchor="nw",
            fill=text_color,
            font=("Segoe UI", 11),
            width=self._canvas.winfo_width() - 40 if self._canvas.winfo_width() > 1 else 500,
            text=preview
        )
        
        # Reset scroll for text display
        self._canvas.xview_moveto(0.0)
        self._canvas.yview_moveto(0.0)

    def set_title(self, text: str):
        """Set slide title"""
        if self._title_label:
            self._title_label.config(text=text)
    
    def update_theme(self, colors: ThemeColors):
        """Update theme colors"""
        self._colors = colors
        if self._title_label:
            self._title_label.config(foreground=colors.fg_primary)
        if self._canvas:
            self._canvas.config(
                bg=colors.bg_tertiary,
                highlightbackground=colors.border,
                highlightcolor=colors.border_focus
            )
            # Redraw text if no image is displayed
            if not self._current_image:
                self._canvas.delete("all")
                preview = (self._last_text[:500] if self._last_text else "Нет изображения.")
                self._canvas.create_text(
                    20, 20,
                    anchor="nw",
                    fill=colors.fg_primary,
                    font=("Segoe UI", 11),
                    width=self._canvas.winfo_width() - 40 if self._canvas.winfo_width() > 1 else 500,
                    text=preview
                )

    def _show_error(self, message: str):
        """Show error message on canvas"""
        self._canvas.delete("all")
        # Modern error message styling
        error_color = self._colors.error if self._colors else "#E74C3C"
        self._canvas.create_text(
            20, 20,
            anchor="nw",
            fill=error_color,
            font=("Segoe UI", 11),
            width=self._canvas.winfo_width() - 40 if self._canvas.winfo_width() > 1 else 500,
            text=message
        )

    def _redraw_image(self, preserve_scroll: bool = True):
        """Redraw image with current zoom
        
        Args:
            preserve_scroll: If True, preserve current scroll position
        """
        if not self._current_image:
            return

        # Get scroll position to preserve
        # Use saved state position if available, otherwise try to get from canvas
        scroll_x = 0.0
        scroll_y = 0.0
        if preserve_scroll:
            # Prefer using saved state position (more reliable)
            if hasattr(self, '_view_state'):
                scroll_x = self._view_state.scroll_x
                scroll_y = self._view_state.scroll_y
            elif self._is_scrolling:
                scroll_x = self._target_scroll_x
                scroll_y = self._target_scroll_y
            else:
                try:
                    scroll_x, scroll_y = self._get_scroll_position()
                except:
                    scroll_x, scroll_y = self._current_scroll_x, self._current_scroll_y
            
            # Update internal state
            self._target_scroll_x = scroll_x
            self._target_scroll_y = scroll_y
            self._current_scroll_x = scroll_x
            self._current_scroll_y = scroll_y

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
        
        # Set scrollregion first
        self._canvas.config(scrollregion=(0, 0, scaled_size[0], scaled_size[1]))
        
        # Force canvas update to ensure scrollregion is applied
        self._canvas.update_idletasks()
        
        # Restore scroll position immediately after scrollregion is set
        if preserve_scroll:
            self._restore_scroll_position(scroll_x, scroll_y)

    def _on_pan_start(self, event):
        """Handle pan start"""
        self._canvas.scan_mark(event.x, event.y)

    def _on_pan_move(self, event):
        """Handle pan move"""
        self._canvas.scan_dragto(event.x, event.y, gain=1)
        # Update current scroll position during pan
        self._current_scroll_x, self._current_scroll_y = self._get_scroll_position()
        self._target_scroll_x = self._current_scroll_x
        self._target_scroll_y = self._current_scroll_y
    
    def _on_pan_end(self, event):
        """Handle pan end - save scroll position"""
        self._save_scroll_position()
        self._save_current_state()
    
    def _on_wheel_scroll(self, event):
        """Handle wheel scroll - save position"""
        self._save_scroll_position()
    
    def _on_canvas_configure(self, event):
        """Handle canvas resize"""
        # Save scroll position when canvas is resized
        self._save_current_state()
    
    def _schedule_scroll_save(self):
        """Schedule periodic scroll position save"""
        if self._canvas:
            self._save_scroll_position()
            # Schedule next save in 200ms to avoid too frequent saves
            try:
                self._canvas.after(200, self._schedule_scroll_save)
            except tk.TclError:
                # Canvas was destroyed, stop scheduling
                pass
    
    def _get_scroll_position(self) -> Tuple[float, float]:
        """Get current scroll position as fractions"""
        if not self._canvas:
            return (0.0, 0.0)
        
        try:
            # Get scrollbar positions (0.0 to 1.0)
            xview = self._canvas.xview()
            yview = self._canvas.yview()
            return (xview[0] if xview else 0.0, yview[0] if yview else 0.0)
        except tk.TclError:
            return (0.0, 0.0)
    
    def _restore_scroll_position(self, scroll_x: float, scroll_y: float):
        """Restore scroll position from fractions (immediate)"""
        if not self._canvas or not self._current_image:
            return
        
        try:
            # Clamp values to valid range
            scroll_x = max(0.0, min(1.0, scroll_x))
            scroll_y = max(0.0, min(1.0, scroll_y))
            
            # Ensure scrollregion is set before moving
            original_size = (self._current_image.width, self._current_image.height)
            scaled_size = self._zoom_controller.get_scaled_size(original_size)
            
            # Always update scrollregion to ensure it's correct
            self._canvas.config(scrollregion=(0, 0, scaled_size[0], scaled_size[1]))
            self._canvas.update_idletasks()
            
            # Restore scroll position
            self._canvas.xview_moveto(scroll_x)
            self._canvas.yview_moveto(scroll_y)
            
            # Update current and target positions
            self._current_scroll_x = scroll_x
            self._current_scroll_y = scroll_y
            self._target_scroll_x = scroll_x
            self._target_scroll_y = scroll_y
            self._is_scrolling = False  # Stop smooth scrolling when restoring immediately
        except tk.TclError:
            pass
    
    def _smooth_restore_scroll_position(self, scroll_x: float, scroll_y: float):
        """Restore scroll position with smooth lerp animation"""
        if not self._canvas:
            return
        
        try:
            # Clamp values to valid range
            scroll_x = max(0.0, min(1.0, scroll_x))
            scroll_y = max(0.0, min(1.0, scroll_y))
            
            # Set target for smooth lerp
            self._target_scroll_x = scroll_x
            self._target_scroll_y = scroll_y
            
            # Get current position if not set
            if self._current_scroll_x == 0.0 and self._current_scroll_y == 0.0:
                self._current_scroll_x, self._current_scroll_y = self._get_scroll_position()
            
            # Start smooth scrolling
            self._is_scrolling = True
        except tk.TclError:
            pass
    
    def _animate_scroll(self):
        """Animate smooth scroll using lerp (like Unity)"""
        if not self._canvas:
            return
        
        try:
            if self._is_scrolling:
                # Calculate lerp (linear interpolation)
                # Lerp formula: current = current + (target - current) * speed
                diff_x = self._target_scroll_x - self._current_scroll_x
                diff_y = self._target_scroll_y - self._current_scroll_y
                
                # Check if we're close enough to stop
                if abs(diff_x) < 0.001 and abs(diff_y) < 0.001:
                    self._current_scroll_x = self._target_scroll_x
                    self._current_scroll_y = self._target_scroll_y
                    self._is_scrolling = False
                else:
                    # Apply lerp
                    self._current_scroll_x += diff_x * self._scroll_lerp_speed
                    self._current_scroll_y += diff_y * self._scroll_lerp_speed
                    
                    # Clamp values
                    self._current_scroll_x = max(0.0, min(1.0, self._current_scroll_x))
                    self._current_scroll_y = max(0.0, min(1.0, self._current_scroll_y))
                    
                    # Apply to canvas
                    self._canvas.xview_moveto(self._current_scroll_x)
                    self._canvas.yview_moveto(self._current_scroll_y)
            
            # Schedule next frame (60 FPS = ~16ms)
            self._scroll_animation_id = self._canvas.after(16, self._animate_scroll)
        except tk.TclError:
            # Canvas was destroyed, stop animation
            self._is_scrolling = False
            pass
    
    def _save_scroll_position(self, event=None):
        """Save current scroll position to state"""
        if self._current_slide_id is not None and self._current_image is not None:
            # Use target position if scrolling, otherwise get current
            if self._is_scrolling:
                scroll_x = self._target_scroll_x
                scroll_y = self._target_scroll_y
            else:
                scroll_x, scroll_y = self._get_scroll_position()
                self._target_scroll_x = scroll_x
                self._target_scroll_y = scroll_y
            
            self._view_state.scroll_x = scroll_x
            self._view_state.scroll_y = scroll_y
    
    def _save_current_state(self):
        """Save current view state (zoom and scroll)"""
        if self._current_slide_id is not None and self._current_image is not None:
            # Always get actual current position from canvas
            try:
                scroll_x, scroll_y = self._get_scroll_position()
            except:
                scroll_x, scroll_y = self._current_scroll_x, self._current_scroll_y
            
            # Update internal state
            self._current_scroll_x = scroll_x
            self._current_scroll_y = scroll_y
            self._target_scroll_x = scroll_x
            self._target_scroll_y = scroll_y

            self._view_state.zoom = self._zoom_controller.zoom
            self._view_state.scroll_x = scroll_x
            self._view_state.scroll_y = scroll_y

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

        # Save state BEFORE zoom change is applied to redraw
        # This ensures we save the current state before it changes
        if self._current_slide_id is not None:
            self._save_current_state()

        # Get current canvas coordinates before zoom
        canvas_x = self._canvas.canvasx(event.x)
        canvas_y = self._canvas.canvasy(event.y)
        original_size = (self._current_image.width, self._current_image.height)
        old_scaled_size = self._zoom_controller.get_scaled_size(original_size)
        old_scaled_size = (int(original_size[0] * old_zoom), int(original_size[1] * old_zoom))

        # Redraw image (this will preserve current scroll, but we'll recalculate)
        self._redraw_image(preserve_scroll=True)

        # Calculate new scaled size
        new_scaled_size = self._zoom_controller.get_scaled_size(original_size)
        canvas_size = (
            self._canvas.winfo_width() or 1,
            self._canvas.winfo_height() or 1
        )

        # Calculate pan offset to keep point under cursor
        frac_x, frac_y = self._zoom_controller.calculate_pan_offset(
            event.x,
            event.y,
            canvas_x,
            canvas_y,
            old_zoom,
            new_scaled_size,
            canvas_size
        )

        # Restore scroll position with calculated offset
        self._restore_scroll_position(frac_x, frac_y)
        
        # Save state after zoom (with new zoom level)
        self._save_current_state()

