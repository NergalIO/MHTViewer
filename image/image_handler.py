"""
Image handling utilities
"""
import io
from typing import Optional, Tuple
from PIL import Image, ImageTk


class ImageHandler:
    """Handles PIL image operations and availability checking"""

    _pil_available: Optional[bool] = None
    _resample_filter: Optional[int] = None

    @classmethod
    def initialize(cls):
        """Initialize PIL availability and resample filter"""
        if cls._pil_available is not None:
            return

        try:
            resampling_enum = getattr(Image, "Resampling", None)
            if resampling_enum and hasattr(resampling_enum, "LANCZOS"):
                cls._resample_filter = resampling_enum.LANCZOS
            else:
                fallback = getattr(Image, "LANCZOS", None)
                if fallback is None:
                    fallback = getattr(Image, "BICUBIC", None)
                if fallback is None:
                    fallback = getattr(Image, "NEAREST", None)
                cls._resample_filter = fallback

            cls._pil_available = True
        except ImportError:
            cls._pil_available = False
            cls._resample_filter = None

    @classmethod
    def is_available(cls) -> bool:
        """Check if PIL is available"""
        cls.initialize()
        return cls._pil_available

    @classmethod
    def get_resample_filter(cls) -> Optional[int]:
        """Get resample filter for image resizing"""
        cls.initialize()
        return cls._resample_filter

    @staticmethod
    def open_image(data: bytes) -> Optional[Image.Image]:
        """Open image from bytes"""
        try:
            return Image.open(io.BytesIO(data))
        except Exception:
            return None

    @staticmethod
    def resize_image(
        image: Image.Image, 
        size: Tuple[int, int], 
        resample_filter: Optional[int] = None
    ) -> Image.Image:
        """Resize image with given filter"""
        if resample_filter is None:
            resample_filter = ImageHandler.get_resample_filter() or Image.NEAREST
        return image.resize(size, resample_filter)

    @staticmethod
    def to_photo_image(image: Image.Image) -> ImageTk.PhotoImage:
        """Convert PIL Image to PhotoImage"""
        return ImageTk.PhotoImage(image)

