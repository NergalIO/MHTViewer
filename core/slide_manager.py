"""
Slide navigation and management
"""
from typing import List, Optional
from core.slide import Slide


class SlideManager:
    """Manages slide navigation and state"""

    def __init__(self, slides: Optional[List[Slide]] = None):
        self._slides: List[Slide] = slides or []
        self._current_index: int = 0

    @property
    def slides(self) -> List[Slide]:
        """Get all slides"""
        return self._slides

    @property
    def current_index(self) -> int:
        """Get current slide index"""
        return self._current_index

    @property
    def current_slide(self) -> Optional[Slide]:
        """Get current slide"""
        if not self._slides:
            return None
        return self._slides[self._current_index]

    @property
    def count(self) -> int:
        """Get total number of slides"""
        return len(self._slides)

    @property
    def has_slides(self) -> bool:
        """Check if there are any slides"""
        return len(self._slides) > 0

    def load_slides(self, slides: List[Slide]):
        """Load new slides and reset to first slide"""
        self._slides = slides
        self._current_index = 0

    def next(self) -> Optional[Slide]:
        """Move to next slide (wraps around)"""
        if not self._slides:
            return None
        self._current_index = (self._current_index + 1) % len(self._slides)
        return self.current_slide

    def previous(self) -> Optional[Slide]:
        """Move to previous slide (wraps around)"""
        if not self._slides:
            return None
        self._current_index = (self._current_index - 1) % len(self._slides)
        return self.current_slide

    def go_to(self, index: int) -> Optional[Slide]:
        """Go to specific slide index"""
        if not self._slides or not (0 <= index < len(self._slides)):
            return None
        self._current_index = index
        return self.current_slide

    def get_slide_number(self) -> int:
        """Get current slide number (1-based)"""
        return self._current_index + 1 if self._slides else 0

