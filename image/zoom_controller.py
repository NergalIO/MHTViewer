"""
Zoom and pan controller for image viewing
"""
import math
import time
from typing import Optional, Tuple
from PIL import Image


class ZoomController:
    """Manages zoom and pan state for image viewing"""

    def __init__(
        self,
        zoom_step_min: float = 0.002,
        zoom_step_max: float = 0.08,
        zoom_min: float = 0.1,
        zoom_max: float = 8.0
    ):
        self._zoom: float = 1.0
        self._zoom_step_min = zoom_step_min
        self._zoom_step_max = zoom_step_max
        self._zoom_min = zoom_min
        self._zoom_max = zoom_max
        self._last_zoom_ts: Optional[float] = None

    @property
    def zoom(self) -> float:
        """Get current zoom level"""
        return self._zoom

    def reset(self):
        """Reset zoom to 1.0"""
        self._zoom = 1.0
        self._last_zoom_ts = None

    def compute_zoom_factor(self, direction: int) -> float:
        """
        Compute zoom factor based on scroll speed
        
        Args:
            direction: 1 for zoom in, -1 for zoom out
            
        Returns:
            Zoom factor multiplier
        """
        now = time.perf_counter()
        dt = None
        if self._last_zoom_ts is not None:
            dt = now - self._last_zoom_ts
        self._last_zoom_ts = now

        # First event - use minimum speed
        if dt is None:
            speed = 0.0
        else:
            # Limit interval to remove outliers
            dt = max(1e-4, min(dt, 0.6))
            max_dt = 0.4
            speed = (max_dt - dt) / max_dt
            speed = max(0.0, min(1.0, speed))

        # Logarithmic scaling for speed
        if speed <= 0.0:
            log_scale = 0.0
        else:
            log_scale = math.log1p(speed * 9.0) / math.log(10.0)

        step = self._zoom_step_min + (self._zoom_step_max - self._zoom_step_min) * log_scale
        return 1.0 + direction * step

    def apply_zoom(self, factor: float) -> bool:
        """
        Apply zoom factor with limits
        
        Args:
            factor: Zoom multiplier
            
        Returns:
            True if zoom changed, False otherwise
        """
        new_zoom = self._zoom * factor
        new_zoom = max(self._zoom_min, min(self._zoom_max, new_zoom))
        
        if abs(new_zoom - self._zoom) < 1e-3:
            return False
        
        self._zoom = new_zoom
        return True

    def get_scaled_size(self, original_size: Tuple[int, int]) -> Tuple[int, int]:
        """
        Get scaled image size based on current zoom
        
        Args:
            original_size: (width, height) of original image
            
        Returns:
            (scaled_width, scaled_height)
        """
        w, h = original_size
        return (max(1, int(w * self._zoom)), max(1, int(h * self._zoom)))

    def calculate_pan_offset(
        self,
        event_x: int,
        event_y: int,
        canvas_x: float,
        canvas_y: float,
        old_zoom: float,
        new_size: Tuple[int, int],
        canvas_size: Tuple[int, int]
    ) -> Tuple[float, float]:
        """
        Calculate pan offset to keep point under cursor after zoom
        
        Args:
            event_x: Mouse X position
            event_y: Mouse Y position
            canvas_x: Canvas X coordinate (with scroll)
            canvas_y: Canvas Y coordinate (with scroll)
            old_zoom: Zoom level before change
            new_size: New image size (width, height)
            canvas_size: Canvas size (width, height)
            
        Returns:
            (fraction_x, fraction_y) for xview_moveto/yview_moveto
        """
        if old_zoom == 0:
            return (0.0, 0.0)

        # Image coordinates before zoom
        img_x = canvas_x / old_zoom
        img_y = canvas_y / old_zoom

        # Image coordinates after zoom
        world_x = img_x * self._zoom
        world_y = img_y * self._zoom

        # Calculate offset to keep point under cursor
        left_x = world_x - event_x
        top_y = world_y - event_y

        # Convert to fractions
        img_w, img_h = new_size
        canvas_w, canvas_h = canvas_size
        img_w = max(img_w, canvas_w)
        img_h = max(img_h, canvas_h)

        frac_x = 0.0 if img_w == 0 else left_x / img_w
        frac_y = 0.0 if img_h == 0 else top_y / img_h

        # Clamp to [0, 1]
        frac_x = max(0.0, min(1.0, frac_x))
        frac_y = max(0.0, min(1.0, frac_y))

        return (frac_x, frac_y)

