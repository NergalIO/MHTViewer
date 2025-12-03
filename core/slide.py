"""
Slide data model
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Slide:
    """Represents a single slide with title, media content, and comment"""
    title: str
    media: Optional[bytes]
    media_type: str
    comment: str

    def has_media(self) -> bool:
        """Check if slide has media content"""
        return self.media is not None and len(self.media) > 0

    def has_comment(self) -> bool:
        """Check if slide has comment text"""
        return bool(self.comment.strip())

    def is_valid(self) -> bool:
        """Check if slide has at least media or comment"""
        return self.has_media() or self.has_comment()

