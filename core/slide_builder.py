"""
Slide building logic from MHT parts
"""
import os
import base64
from typing import List, Dict, Optional
from bs4 import BeautifulSoup

from core.slide import Slide


class SlideBuilder:
    """Builds Slide objects from parsed MHT parts"""

    @staticmethod
    def build_slides(parts: List[Dict]) -> List[Slide]:
        """
        Build slides from parsed MHT parts
        
        Args:
            parts: List of parsed MHT parts
            
        Returns:
            List of Slide objects
        """
        locator = SlideBuilder._build_locator(parts)
        slides = []

        for idx, part in enumerate(parts):
            ctype = (part.get("content_type") or "").lower()
            if not ctype.startswith("text/html"):
                continue

            slide = SlideBuilder._build_slide_from_html(part, idx, locator)
            if slide and slide.is_valid():
                slides.append(slide)

        return slides

    @staticmethod
    def _build_locator(parts: List[Dict]) -> Dict[str, Dict]:
        """Build a locator dictionary for finding parts by name"""
        locator = {}
        for idx, part in enumerate(parts):
            name = (part.get("name") or f"part_{idx}").strip()
            locator[name] = part
            loc_header = (part.get("name") or "").strip("<>")
            if loc_header:
                locator[loc_header] = part
        return locator

    @staticmethod
    def _build_slide_from_html(
        part: Dict, 
        index: int, 
        locator: Dict[str, Dict]
    ) -> Optional[Slide]:
        """Build a single slide from HTML part"""
        html = part.get("content_bytes", b"").decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")
        
        title = SlideBuilder._extract_title(soup, index)
        comment = SlideBuilder._extract_comment(soup)
        img_content = SlideBuilder._extract_image(soup, locator)

        return Slide(
            title=title,
            media=img_content,
            media_type="image/auto" if img_content else "",
            comment=comment.strip()
        )

    @staticmethod
    def _extract_title(soup: BeautifulSoup, index: int) -> str:
        """Extract title from HTML"""
        if soup.title and soup.title.string:
            return soup.title.string.strip()
        return f"slide_{index + 1}"

    @staticmethod
    def _extract_comment(soup: BeautifulSoup) -> str:
        """Extract comment text from HTML"""
        paragraphs = soup.select(".comment, .notes, p")
        return "\n".join(p.get_text(strip=True) for p in paragraphs)

    @staticmethod
    def _extract_image(soup: BeautifulSoup, locator: Dict[str, Dict]) -> Optional[bytes]:
        """Extract image content from HTML"""
        img_tag = soup.find("img")
        if not img_tag or not img_tag.get("src"):
            return None

        src = img_tag["src"]
        
        # CID reference
        if src.startswith("cid:"):
            return SlideBuilder._get_image_from_cid(src, locator)
        
        # Data URI
        if src.startswith("data:image"):
            return SlideBuilder._get_image_from_data_uri(src)
        
        # File reference
        return SlideBuilder._get_image_from_reference(src, locator)

    @staticmethod
    def _get_image_from_cid(src: str, locator: Dict[str, Dict]) -> Optional[bytes]:
        """Get image from CID reference"""
        key = src.replace("cid:", "").strip("<>")
        target = locator.get(key)
        if target:
            return target.get("content_bytes", b"")
        return None

    @staticmethod
    def _get_image_from_data_uri(src: str) -> Optional[bytes]:
        """Get image from data URI"""
        try:
            header, data = src.split(",", 1)
            return base64.b64decode(data)
        except Exception:
            return None

    @staticmethod
    def _get_image_from_reference(src: str, locator: Dict[str, Dict]) -> Optional[bytes]:
        """Get image from file reference"""
        target = locator.get(src) or locator.get(os.path.basename(src))
        if target:
            return target.get("content_bytes", b"")
        return None

